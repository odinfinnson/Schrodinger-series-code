// Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
// Companion code to the Schrödinger Series — see LICENSE.
// schrodinger.cu — the Schrödinger equation on the GPU (CUDA / free NVIDIA developer tools).
//
// The CUDA twin of schrodinger.py — same grid, same finite-difference
// Hamiltonian, same two claims from the Library of Awesome lectures:
//
//   Part 4: H psi = E psi — only certain energies are allowed.
//           (cuSOLVER Hermitian eigensolve of the discretised H.)
//   Part 3: |psi|^2 is the probability, and the books always balance.
//           (RK4 propagation on-device; total probability read back with
//           cuBLAS nrm2 — it must stay 1.)
//
// Status: written 2026-12-02 alongside the tested Python reference.
// Bench-compile pending on the team's GPU laptop (MSI, RTX 4050 —
// CUDA toolkit install is a scheduled laptop-sitting item):
//   nvcc -O2 -o schrodinger schrodinger.cu -lcusolver -lcublas
// Units: hbar = m = 1.

#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <cuComplex.h>
#include <cublas_v2.h>
#include <cusolverDn.h>

#define CHECK_CUDA(x) do { cudaError_t e = (x); if (e != cudaSuccess) { \
    fprintf(stderr, "CUDA error %s at %s:%d\n", cudaGetErrorString(e), __FILE__, __LINE__); exit(1); } } while (0)
#define CHECK_CUBLAS(x) do { cublasStatus_t s = (x); if (s != CUBLAS_STATUS_SUCCESS) { \
    fprintf(stderr, "cuBLAS error %d at %s:%d\n", (int)s, __FILE__, __LINE__); exit(1); } } while (0)
#define CHECK_CUSOLVER(x) do { cusolverStatus_t s = (x); if (s != CUSOLVER_STATUS_SUCCESS) { \
    fprintf(stderr, "cuSOLVER error %d at %s:%d\n", (int)s, __FILE__, __LINE__); exit(1); } } while (0)

// H psi with H = -1/2 d^2/dx^2 + V(x), Dirichlet edges (psi = 0 outside).
__global__ void apply_hamiltonian(const cuDoubleComplex* psi, const double* V,
                                  cuDoubleComplex* out, int n, double inv_dx2) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    cuDoubleComplex c = psi[i];
    cuDoubleComplex lap = make_cuDoubleComplex(-2.0 * c.x, -2.0 * c.y);
    if (i > 0)     lap = cuCadd(lap, psi[i - 1]);
    if (i < n - 1) lap = cuCadd(lap, psi[i + 1]);
    double kin = -0.5 * inv_dx2;
    out[i] = make_cuDoubleComplex(kin * lap.x + V[i] * c.x,
                                  kin * lap.y + V[i] * c.y);
}

// out = a * x (complex scale), for RK4 combinations.
__global__ void scale_vec(const cuDoubleComplex* x, cuDoubleComplex* out,
                          double a, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) out[i] = make_cuDoubleComplex(a * x[i].x, a * x[i].y);
}

// dst += a * src
__global__ void axpy_vec(const cuDoubleComplex* src, cuDoubleComplex* dst,
                         double a, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) dst[i] = cuCadd(dst[i], make_cuDoubleComplex(a * src[i].x, a * src[i].y));
}

// deriv: dpsi/dt = -i H psi  (hbar = 1)
__global__ void deriv_kernel(const cuDoubleComplex* hpsi, cuDoubleComplex* out, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) out[i] = make_cuDoubleComplex(hpsi[i].y, -hpsi[i].x); // -i*(a+bi) = b - ai
}

struct Workspace {
    cuDoubleComplex *psi, *k1, *k2, *k3, *k4, *tmp, *hpsi;
    double* V;
    int n; double inv_dx2;
    int blocks, threads;
};

static void rhs(const Workspace& w, const cuDoubleComplex* in, cuDoubleComplex* out) {
    apply_hamiltonian<<<w.blocks, w.threads>>>(in, w.V, w.hpsi, w.n, w.inv_dx2);
    deriv_kernel<<<w.blocks, w.threads>>>(w.hpsi, out, w.n);
}

static void rk4_step(Workspace& w, double dt) {
    // k1 = f(psi); k2 = f(psi + dt/2 k1); k3 = f(psi + dt/2 k2); k4 = f(psi + dt k3)
    rhs(w, w.psi, w.k1);
    scale_vec<<<w.blocks, w.threads>>>(w.psi, w.tmp, 1.0, w.n);
    axpy_vec<<<w.blocks, w.threads>>>(w.k1, w.tmp, dt / 2, w.n);
    rhs(w, w.tmp, w.k2);
    scale_vec<<<w.blocks, w.threads>>>(w.psi, w.tmp, 1.0, w.n);
    axpy_vec<<<w.blocks, w.threads>>>(w.k2, w.tmp, dt / 2, w.n);
    rhs(w, w.tmp, w.k3);
    scale_vec<<<w.blocks, w.threads>>>(w.psi, w.tmp, 1.0, w.n);
    axpy_vec<<<w.blocks, w.threads>>>(w.k3, w.tmp, dt, w.n);
    rhs(w, w.tmp, w.k4);
    // psi += dt/6 (k1 + 2 k2 + 2 k3 + k4)
    axpy_vec<<<w.blocks, w.threads>>>(w.k1, w.psi, dt / 6, w.n);
    axpy_vec<<<w.blocks, w.threads>>>(w.k2, w.psi, dt / 3, w.n);
    axpy_vec<<<w.blocks, w.threads>>>(w.k3, w.psi, dt / 3, w.n);
    axpy_vec<<<w.blocks, w.threads>>>(w.k4, w.psi, dt / 6, w.n);
}

int main() {
    const int n = 400;
    const double x_min = -6.0, x_max = 6.0;
    const double dx = (x_max - x_min) / (n - 1);
    std::vector<double> x(n), Vh(n);
    for (int i = 0; i < n; ++i) { x[i] = x_min + i * dx; Vh[i] = 0.5 * x[i] * x[i]; } // harmonic well

    // ---- Part 4: stationary states via cuSOLVER (host-assembled H) ----
    std::vector<double> H((size_t)n * n, 0.0);
    double inv_dx2 = 1.0 / (dx * dx);
    for (int i = 0; i < n; ++i) {
        H[(size_t)i * n + i] = inv_dx2 + Vh[i];            // -0.5 * (-2/dx^2) + V
        if (i > 0)     H[(size_t)i * n + (i - 1)] = -0.5 * inv_dx2;
        if (i < n - 1) H[(size_t)i * n + (i + 1)] = -0.5 * inv_dx2;
    }
    cusolverDnHandle_t solver;
    CHECK_CUSOLVER(cusolverDnCreate(&solver));
    double* dA; double* dW; int* dInfo; int lwork = 0;
    CHECK_CUDA(cudaMalloc(&dA, sizeof(double) * (size_t)n * n));
    CHECK_CUDA(cudaMalloc(&dW, sizeof(double) * n));
    CHECK_CUDA(cudaMalloc(&dInfo, sizeof(int)));
    CHECK_CUDA(cudaMemcpy(dA, H.data(), sizeof(double) * (size_t)n * n, cudaMemcpyHostToDevice));
    CHECK_CUSOLVER(cusolverDnDsyevd_bufferSize(solver, CUSOLVER_EIG_MODE_NOVECTOR,
                       CUBLAS_FILL_MODE_LOWER, n, dA, n, dW, &lwork));
    double* dWork;
    CHECK_CUDA(cudaMalloc(&dWork, sizeof(double) * lwork));
    CHECK_CUSOLVER(cusolverDnDsyevd(solver, CUSOLVER_EIG_MODE_NOVECTOR,
                   CUBLAS_FILL_MODE_LOWER, n, dA, n, dW, dWork, lwork, dInfo));
    std::vector<double> evals(n);
    CHECK_CUDA(cudaMemcpy(evals.data(), dW, sizeof(double) * n, cudaMemcpyDeviceToHost));
    printf("Harmonic well, allowed energies (expect ~0.5, 1.5, 2.5, 3.5):\n  %.3f %.3f %.3f %.3f\n",
           evals[0], evals[1], evals[2], evals[3]);
    cusolverDnDestroy(solver);
    cudaFree(dA); cudaFree(dW); cudaFree(dInfo); cudaFree(dWork);

    // ---- Part 3: free packet propagation, the books must balance ----
    Workspace w; w.n = n; w.inv_dx2 = inv_dx2; w.threads = 256; w.blocks = (n + 255) / 256;
    size_t cbytes = sizeof(cuDoubleComplex) * n;
    CHECK_CUDA(cudaMalloc(&w.psi, cbytes)); CHECK_CUDA(cudaMalloc(&w.k1, cbytes));
    CHECK_CUDA(cudaMalloc(&w.k2, cbytes));  CHECK_CUDA(cudaMalloc(&w.k3, cbytes));
    CHECK_CUDA(cudaMalloc(&w.k4, cbytes));  CHECK_CUDA(cudaMalloc(&w.tmp, cbytes));
    CHECK_CUDA(cudaMalloc(&w.hpsi, cbytes));
    CHECK_CUDA(cudaMalloc(&w.V, sizeof(double) * n));
    std::vector<double> zeroV(n, 0.0);  // V = 0 — Part 2's free case
    CHECK_CUDA(cudaMemcpy(w.V, zeroV.data(), sizeof(double) * n, cudaMemcpyHostToDevice));
    std::vector<cuDoubleComplex> psi0(n);
    double norm = 0.0;
    for (int i = 0; i < n; ++i) {
        double g = exp(-((x[i] + 2.0) * (x[i] + 2.0)) / (4 * 0.36));
        double ph = 2.0 * x[i];
        psi0[i] = make_cuDoubleComplex(g * cos(ph), g * sin(ph));
        norm += g * g;
    }
    norm = sqrt(norm);
    for (auto& p : psi0) { p.x /= norm; p.y /= norm; }
    CHECK_CUDA(cudaMemcpy(w.psi, psi0.data(), cbytes, cudaMemcpyHostToDevice));

    cublasHandle_t blas;
    CHECK_CUBLAS(cublasCreate(&blas));
    double nrm = 0.0;
    CHECK_CUBLAS(cublasDznrm2(blas, n, w.psi, 1, &nrm));
    printf("Free packet: total probability %.6f", nrm * nrm);
    for (int s = 0; s < 50; ++s) rk4_step(w, 0.02);
    CHECK_CUDA(cudaDeviceSynchronize());
    CHECK_CUBLAS(cublasDznrm2(blas, n, w.psi, 1, &nrm));
    printf(" -> %.6f after 50 steps\n", nrm * nrm);
    cublasDestroy(blas);
    return 0;
}

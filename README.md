# Project-Alpha-Takens-Koopman: Temporal Function Lifting for Prognostics and Health Management (PHM)

## Project Overview

This repository contains the reference implementation of **Temporal Function Lifting**, an advanced mathematical framework for Prognostics and Health Management (PHM). The core objective of this project is to address the inherent challenges of predicting the Remaining Useful Life (RUL) of complex, non-linear dynamical systems undergoing continuous degradation. By leveraging temporal function lifting, we transform scalar time-series observables into rich, high-dimensional spaces where non-linear system dynamics exhibit globally or locally linear characteristics, thereby enabling highly accurate, long-horizon prognostic predictions.

## Theoretical Background

The methodology is firmly grounded in the intersection of topological dynamical systems and infinite-dimensional operator theory.

### Takens' Embedding Theorem
In physical systems where full state observation is impossible, we rely on Takens' Delay Embedding Theorem. Let $\mathcal{M}$ be a compact manifold representing the state space of the dynamical system, and let $\phi: \mathcal{M} \to \mathcal{M}$ be a smooth diffeomorphism representing the discrete-time dynamics. For a smooth observation function $y_t = g(x_t)$, Takens' theorem guarantees that the delay coordinate map $\Phi(x) = [g(x), g(\phi(x)), \dots, g(\phi^{2d}(x))]^T$ is an embedding, provided $d$ is the box-counting dimension of the attractor. This allows us to reconstruct a topologically equivalent phase space strictly from a single scalar observable, forming the foundational state representation for our prognostic model.

### Koopman Operator Theory
While the underlying dynamics on the reconstructed state space are non-linear, the Koopman Operator ($\mathcal{K}$) offers a paradigm shift by considering the evolution of *functions* (observables) defined on the state space. $\mathcal{K}$ is an infinite-dimensional linear operator defined as $\mathcal{K}g(x) = g(\phi(x))$. By identifying the eigenfunctions of the Koopman operator, we can construct a finite-dimensional invariant subspace where the non-linear degradation dynamics progress strictly linearly. This enables the analytical projection of future system states without the need for recursive non-linear state estimation.

## The Method

To operationalize these theoretical constructs for practical PHM applications, we introduce a hybrid algorithmic approach combining unsupervised regime detection with localized spectral analysis.

### DBSCAN-Based Regime Detection
Complex degradation processes rarely follow a single global dynamic; instead, they transition through distinct operational regimes. We employ Density-Based Spatial Clustering of Applications with Noise (DBSCAN) in the Takens-embedded phase space. By analyzing the structural density of the state trajectories, DBSCAN autonomously identifies distinct, cohesive operational states and structural degradation regimes without prior labeling.

### Affine Pullbacks
Within each identified regime, we approximate the Koopman eigenfunctions. Because the global Koopman operator is infinite-dimensional, we utilize locally optimal finite-dimensional approximations. Through **Affine Pullbacks**, we map the linear evolution of the Koopman eigenfunctions back to the reconstructed state space. This yields a set of piecewise, locally affine transformations that govern the system's evolution, allowing us to stitch together localized linear predictors into a globally accurate RUL model.

## Results Summary

Extensive validation on simulated and empirical run-to-failure datasets demonstrates the exceptional predictive fidelity of the Temporal Function Lifting approach.
* **Predictive Accuracy:** The model achieved Mean Squared Error (MSE) scores consistently ranging between **$0.0001$ and $0.0007$** across validation sets.
* **RUL Capture:** The integration of regime detection and affine pullbacks allowed the model to successfully capture **piecewise linear RUL** trajectories, accurately modeling abrupt transitions in degradation rates that traditional monolithic recurrent models typically fail to anticipate.

## Installation and Usage

### Prerequisites
Ensure you have Python 3.8+ installed. 

### Installation
Clone the repository and install the requisite dependencies:
```bash
git clone https://github.com/username/Project-Alpha-Takens-Koopman.git
cd Project-Alpha-Takens-Koopman
pip install -r requirements.txt
```

### Running Validations
To execute the core validation scripts and reproduce the MSE metrics:
```bash
# Run the full pipeline: Takens Embedding -> DBSCAN -> Koopman Pullback -> RUL Evaluation
python scripts/run_validation.py --dataset empirical_rtf.csv --delay_dim 5 --time_delay 1
```

Detailed algorithmic configurations and hyperparameter sweeps are documented within the `config/` directory.

---
*Developed as part of Project Alpha.*

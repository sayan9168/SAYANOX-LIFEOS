# LIFEOS research protocols

## LIFEOS-R002: trajectory-holdout equation-discovery benchmark

### Research question

How does sparse polynomial regression behave when trained on noisy observations from some initial conditions and evaluated on separate trajectories from unseen initial conditions?

### Ground-truth system

- dx/dt = 1.1x - 0.4xy
- dy/dt = 0.1xy - 0.4y

The simulator uses fourth-order Runge–Kutta integration. The benchmark computes the analytic vector field for scoring.

### Procedure

1. Generate trajectories from distinct initial populations.
2. Add seeded, independent Gaussian measurement noise to observed states.
3. Estimate training derivatives using local-polynomial smoothing or numpy.gradient.
4. Randomly split whole trajectory IDs into training and test groups.
5. Fit sparse polynomial models on training trajectories only.
6. Evaluate predictions on clean held-out states against the analytic vector field.
7. Report RMSE, relative RMSE, training R², selected term count, and split provenance.
8. Repeat across seeds, noise levels, sampling intervals, windows, and thresholds.

## LIFEOS-R003: local-polynomial derivative estimator

At each time point, select an odd-sized local window. Center timestamps at the evaluation time and scale by the maximum absolute offset. Fit a polynomial by least squares and use its linear coefficient divided by the time scale as the derivative estimate.

This is a local smoothing estimator, not a universal denoiser. Larger windows may reduce variance but increase bias near sharp transitions or rapidly changing dynamics. The current benchmark uses a quadratic local fit. Pre-specify the window and report sensitivity across plausible settings.

## Leakage control

All samples from a trajectory belong to exactly one split. Do not randomly split adjacent time points from the same trajectory. Derivative estimation is performed independently within each trajectory.

## Threats to validity

- The feature family contains the known ground-truth polynomial terms.
- Only a synthetic two-species system is benchmarked.
- Smoothing introduces a bias-variance trade-off and can perform worse than finite differences.
- Initial-condition coverage affects identifiability and extrapolation.
- Low error is not evidence of causal discovery, real-world validity, or scientific novelty.

## Reproducibility record

Store code revision, seed, simulator parameters, initial conditions, time step, noise level, derivative estimator and window, split IDs, polynomial degree, threshold, and metrics. Report distributions across repeated seeds.

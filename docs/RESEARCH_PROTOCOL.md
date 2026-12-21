# LIFEOS-R002: trajectory-holdout equation-discovery benchmark

## Research question

How does sparse polynomial regression behave when trained on noisy observations from some initial conditions and evaluated on separate trajectories from unseen initial conditions?

## Ground-truth system

- dx/dt = 1.1x - 0.4xy
- dy/dt = 0.1xy - 0.4y

The simulator uses fourth-order Runge–Kutta integration. The benchmark computes the analytic vector field for scoring.

## Procedure

1. Generate trajectories from distinct initial populations.
2. Add seeded, independent Gaussian measurement noise to observed state values.
3. Estimate training derivatives with numpy.gradient on noisy observations.
4. Randomly split whole trajectory IDs into training and test groups.
5. Fit one sparse polynomial model per state derivative using training trajectories only.
6. Evaluate predictions on clean held-out states against the analytic vector field.
7. Report RMSE, relative RMSE, training in-sample R², selected term count, and split provenance.
8. Repeat across seeds, noise levels, sampling intervals, and thresholds for a proper study.

## Leakage control

All samples from a trajectory belong to exactly one split. Do not randomly split adjacent time points from the same trajectory: temporal dependence can make evaluation optimistic.

## Threats to validity

- The feature family contains the known ground-truth polynomial terms.
- Only a synthetic two-species system is currently benchmarked.
- Finite differences amplify observation noise.
- Initial-condition coverage affects identifiability and extrapolation.
- A small error is not evidence of causal discovery, real-world validity, or scientific novelty.

## Reproducibility record

Store code revision, seed, simulator parameters, initial conditions, time step, noise level, split IDs, polynomial degree, threshold, and metrics. Report distributions across repeated seeds rather than a single best result.

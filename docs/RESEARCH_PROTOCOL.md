# LIFEOS research protocols

## LIFEOS-R002: trajectory-holdout equation-discovery benchmark

Training and test data are separated by whole trajectory IDs. Fit sparse polynomial models using noisy training observations and derivative estimates. Score predictions on analytic vector fields evaluated at clean held-out states. Never split adjacent points from one trajectory across training and test sets.

## LIFEOS-R003: local-polynomial derivative estimator

At each time point, select an odd-sized local window. Center timestamps at the evaluation time and scale by the maximum absolute offset. Fit a polynomial by least squares and use its linear coefficient divided by the time scale as the derivative estimate. This is a smoothing estimator, not a universal denoiser. Report window sensitivity.

## LIFEOS-R004: multi-system benchmark

### Included mathematical systems

- Lotka–Volterra: dx/dt = 1.1x - 0.4xy; dy/dt = 0.1xy - 0.4y.
- Logistic growth: dx/dt = 0.8x(1 - x/10).
- Lorenz: dx/dt = 10(y-x); dy/dt = x(28-z)-y; dz/dt = xy-(8/3)z.

All are integrated using fixed-step classical RK4. These are synthetic systems with known equations and are not evidence of new scientific discoveries.

### Procedure

1. Generate trajectories from a deterministic schedule of distinct initial conditions.
2. Add seeded Gaussian measurement noise to observed state values.
3. Estimate derivatives independently within each trajectory.
4. Randomly split whole trajectory IDs into training and test groups.
5. Fit sparse polynomial models using training trajectories only.
6. Evaluate on analytic vector fields at clean held-out states.
7. Report target-level RMSE, relative RMSE, and per-test-trajectory RMSE.
8. Report the mean and sample standard deviation of test-trajectory RMSE as descriptive spread, not as a confidence interval.
9. Repeat over seeds, noise levels, sampling intervals, and estimator settings.

### Threats to validity

- The candidate polynomial library may include the known ground-truth terms.
- The systems are idealized synthetic benchmarks, not field observations.
- Lorenz dynamics are sensitive to initial conditions and numerical integration.
- A small test error does not establish causal identification, scientific novelty, or real-world validity.
- Trajectory-level standard deviation is not a calibrated uncertainty interval.

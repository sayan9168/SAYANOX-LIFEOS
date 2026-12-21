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
8. Report across-test-trajectory mean and standard deviation as descriptive spread, not a confidence interval.

## LIFEOS-R005: repeated-seed robustness

1. Predeclare at least two unique integer seeds.
2. Run the same benchmark configuration independently for every seed.
3. Preserve each individual run's target-level RMSE.
4. Report mean, sample standard deviation, median, and empirical 2.5%/97.5% quantiles.
5. Interpret the summary as empirical run-to-run variation for the chosen seeds only. Do not call these values calibrated confidence intervals.

## LIFEOS-R006: noise and threshold sensitivity

1. Predeclare finite, non-negative noise levels and sparse-fit thresholds.
2. Evaluate the Cartesian product of these settings using the same declared seed.
3. Record the full configuration, train/test trajectory IDs, and target metrics for every cell.
4. Treat this as a deterministic sensitivity grid, not a probabilistic uncertainty analysis.
5. Avoid selecting settings based on held-out performance and then presenting the same holdout as an unbiased final estimate.

## Threats to validity

- The candidate polynomial library may include the known ground-truth terms.
- The systems are idealized synthetic benchmarks, not field observations.
- Lorenz dynamics are sensitive to initial conditions and numerical integration.
- A small test error does not establish causal identification, scientific novelty, or real-world validity.
- Repeated-seed quantiles are not calibrated confidence intervals.

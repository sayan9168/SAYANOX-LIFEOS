# LIFEOS-R001: equation discovery on a known dynamical system

## Question

Under which sampling intervals, noise levels, and initial conditions can sparse polynomial regression approximate the vector field of a known predator–prey model?

## Ground-truth equations

- dx/dt = alpha*x - beta*x*y
- dy/dt = delta*x*y - gamma*y

Here x is prey abundance and y is predator abundance.

## Experimental design

1. Generate multiple trajectories from distinct initial conditions.
2. Preserve trajectory identifiers and split train/test by trajectory.
3. Vary sampling interval and documented measurement-noise levels.
4. Estimate derivatives and record estimator settings.
5. Fit models on training trajectories only.
6. Evaluate vector-field error and term recovery on held-out trajectories.
7. Repeat across thresholds and report variability.
8. Compare with ordinary polynomial least squares.

## Threats to validity

Finite differences amplify measurement noise. Correlated features, weak excitation, insufficient observations, and feature-library misspecification can make coefficients non-identifiable. High in-sample R² is not evidence of correct equation recovery, causality, or generalization.

## Reporting

Record code version, data provenance, parameters, initial conditions, time step, noise model, split strategy, threshold, feature library, metrics, and limitations. Do not call a result a scientific discovery without literature review and independent replication.

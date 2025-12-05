library(brms)
library(scales)
library(mvnfast)
library(ggplot2)
library(bayesplot)
library(ggplot2)
library(dplyr)
library(tidyr)
library(Metrics)

# Scaling and Splitting Data

data = read.csv("data/total_weather.csv")
scaled_data = data[, c(2:7)]
scaled_data[, c(1:5)] = scale(scaled_data[, c(1:5)])


set.seed(42)
x_split <- sample(1:nrow(scaled_data), size = round(nrow(scaled_data) * 0.75), replace = FALSE)
X_train <- scaled_data[x_split, ]
X_test <- scaled_data[-x_split, ]


# Defining default prior

prior <- default_prior(value ~ s(TMAX) + s(TMIN) + s(TOBS),
                       data = X_train,
                       family = lognormal())


# Running first model
data_brm <- brm(value ~ s(TMAX) + s(TMIN) + s(TOBS), 
                family = lognormal(),
                data = X_train,
                chains = 4, 
                iter = 1000, 
                warmup = 180,
                thin = 1, 
                prior = prior)
summary(data_brm)
mcmc_acf(data_brm)
prior_summary(data_brm)
plot(data_brm)

# Setting manual prior based on initial model results

manual_prior <- c(
  brms::prior(normal(12.5, 5), class = "Intercept"),
  brms::prior(exponential(1 / 0.49), class = "sds", coef = "s(TMAX)"),
  brms::prior(exponential(1 / 0.41), class = "sds", coef = "s(TMIN)"), 
  brms::prior(normal(0, 1), class= "b", coef = "TOBS")
)

# Running model with manual priors

man_data_brm <- brm(value ~ s(TMAX) + s(TMIN) + TOBS, 
                 family = Gamma(link='log'),
                 data = X_train,
                 chains = 4, 
                 iter = 2000, 
                 warmup = 360,
                 thin = 2, 
                 prior = manual_prior)

# Running Posterior Prediction Check on test data

pp_check(man_data_brm, newdata=X_test) + 
labs(
  title = "Posterior Predictive Check Distribution",
  x = "Energy Generation (MWh)",
  y= "Frequency"
)

summary(man_data_brm)

# Generating posterior prediction samples from test data 
pred_samples = t(posterior_predict(man_data_brm, newdata = X_test))
dim(pred_samples)
y_test = X_test[, 6]
pred_mean = rowMeans(pred_samples)

# Plotting prediction vs actual values with 95% confidence interval

pred_lower = apply(pred_samples, 1, quantile, probs = 0.025)
pred_upper = apply(pred_samples, 1, quantile, probs = 0.975)

plot(pred_mean, pch = 19, col = alpha("blue", 0.5),
     ylim = range(min(y_test) + 1000, max(y_test) + 1000),
     xlab = "Test observation", ylab = "Value", 
     main='Posterior Predictions vs Actual Values')
polygon(c(1:length(y_test), rev(1:length(y_test))),
        c(pred_lower, rev(pred_upper)),
        col = alpha("blue", 0.2), border=NA)
lines(y_test, col = "red", lwd = 2, pch=19)
legend("bottomright", 
       legend = c("Predicted Mean", "Actual Values"),
       col = c(alpha("blue", 0.5), "red"),
       pch = c(19, NA),
       lwd = c(NA, 2),
       lty = c(NA, 1),
       bty='n')

# Result Metrics

bayes_R2(man_data_brm, newdata = X_test)
mape(pred_mean, y_test)




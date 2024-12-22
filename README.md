# Cardinality Estimation
Repository for the Randomized Algorithms Assignment 3.

## Description

This project is a simulation of different algorithms to compute estimations of the cardinality in a data stream.
This probabilistic problem is used commonly in computer science, for example when designing databases and indexing
data streams.

## Installation

To run the simulation, first you need to have Python 3 installed on your machine.
It is recommended to create a virtual environment to install the required packages.
You can do this by running the following command:

```bash
python -m venv venv
```

Then, you can clone the repository and run the following command to install the required packages:

```bash
pip install -r requirements.txt
```

## Usage

To run the simulation, you can use the following command:

```bash
python main.py
```

Alternatively, this script can be installed as a command using:

```bash
pip install .
```

And then be run with the commands:

```bash
cardinality run

cardinality plot
```

To see the full list of parameters received by the `cardinality` command you can use
```bash
cardinality help
```

### Trials

Trials are configured in the `main.py` file, by adding or removing them from the `TRIALS` global variable.
You can change the number of trials, the input data, the algorithm used as well as its parameters to simulate different scenarios.
The results are shown as plots, and the statistical measurements are stored in csv files in the `out` directory. 

An example of setting up trials for increasing the `b` parameter in the HyperLogLog implementation is shown below:

```python
TRIALS = [
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=2, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=3, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=4, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=5, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=6, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=7, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=8, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=9, repetitions=100, hash_family="xxHash32"),
    Trial(estimator=CardinalityEstimator.HLL, dataset=Dataset.RANDOM, alpha=1.3, n=10000, N=200_000, b=10, repetitions=100, hash_family="xxHash32"),
]
```

Many predefined sets of trials can be found in the `trial_sets` subpackage.

### Plots

Plots are configured manually in the `main.py` file. By specifying the values of `X_AXIS`, `Y_AXIS` and `PLOT_TITLE` 
you can control which values are taken from the csv outputs and used to plot the different charts. 

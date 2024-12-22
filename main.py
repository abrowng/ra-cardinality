import argparse
import csv
import os
import sys
from argparse import Namespace
from collections import defaultdict

import numpy as np

from src.hasher import hash_func
from src.hyperloglog import HyperLogLog
from src.plotter import Plotter, ErrorPlotter
from src.recordinality import Recordinality
from src.stream_generator import DataStreamGenerator
from src.trial import Trial, Dataset, CardinalityEstimator

from trial_sets import *

FILENAME = "increasing_rec_k"
X_AXIS = "hll_b"
Y_AXIS = "avg_estimate"
Y_AXIS_ALT = "cardinality"
PLOT_TITLE = "Cardinality Estimates vs Buckets/List size"
PLOT = True

FILE_REPLACE = False

STORE_STREAM = True


TRIALS = INCREASING_HLL_B_FILE


def generate_test_stream(alpha, n, N):
    generator = DataStreamGenerator(alpha, n, N)
    return generator.generate_stream()

def generate_file_stream(filename):
    with open(filename, "r") as f:
        cardinality_counter = set()
        stream = []
        for element in f:
            stream.append(element)
            cardinality_counter.add(element)
        return stream, len(cardinality_counter)


def run_trial(t: Trial, stream: list[str], n: int=10):
    cardinality_estimates = []
    extra_params = {}
    if t.estimator == CardinalityEstimator.HLL:
        for i in range(n):
            random_hash_function = hash_func(count=n, idx=i, hash_family=t.hash_family)
            hyper_log_log_estimator = HyperLogLog(
                t.b,
                hash_function=random_hash_function,
                bias_correction=t.bias_correction,
                range_correction=t.range_correction,
                verbose=True,
            )
            cardinality_estimates.append(hyper_log_log_estimator.estimate(stream))

    elif t.estimator == CardinalityEstimator.REC:
        rks = []
        for i in range(n):
            random_hash_function = hash_func(count=n, idx=i, hash_family=t.hash_family)
            rec_estimator = Recordinality(t.k, hash_function=random_hash_function)
            cardinality_estimates.append(rec_estimator.estimate(stream))
            rks.append(rec_estimator.record_count)
        extra_params["rk"] = rks

    return cardinality_estimates, extra_params


def main():

    parser = argparse.ArgumentParser(
        prog="cardinality",
        description="Program used to estimate cardinality of a data "
                    "stream with HyperLogLog and Recordinality algorithms",
    )
    parser.add_argument("operation", choices=["plot", "run"], default="run")
    parser.add_argument("-f", "--filename", default=FILENAME)
    parser.add_argument("-p", "--plot", action="store_true", default=PLOT)

    parser.add_argument(
        "-x",
        help="X-axis data for plotting",
        required=("plot" in sys.argv or PLOT) and X_AXIS is None,
        default=X_AXIS,
    )
    parser.add_argument(
        "-y",
        help="Y-axis data for plotting",
        required=("plot" in sys.argv or PLOT) and Y_AXIS is None,
        default=Y_AXIS,
    )
    parser.add_argument(
        "-yalt",
        help="Y-axis alt data for plotting",
        required=("plot" in sys.argv or PLOT) and Y_AXIS_ALT is None,
        default=Y_AXIS_ALT,
    )
    parser.add_argument(
        "-t",
        "--title",
        help="Title for the plot",
        required=("plot" in sys.argv or PLOT) and PLOT_TITLE is None,
        default=PLOT_TITLE,
    )

    args = parser.parse_args()
    run(args)


def run(args: Namespace):
    if args.operation == "run":
        if not os.path.exists("out"):
            os.makedirs("out")

        if FILE_REPLACE:
            with open(f"out/{args.filename}.csv", "w", newline="") as file:
                file.truncate(0)
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "algorithm", "dataset", "cardinality", "avg_estimate",
                        "filename", "zipf_n", "zipf_N", "zipf_alpha", "zipf_nN_ratio",
                        "zipf_card_ratio", "hll_b", "bias_correction", "range_correction",
                        "hash_family", "std_estimate", "rec_k", "rec_rk_avg", "rec_rk_std",
                    ],
                )
                writer.writeheader()

        for trial in TRIALS:
            if trial.dataset == Dataset.FILE:
                stream, cardinality = generate_file_stream(trial.filename)
            elif trial.dataset == Dataset.RANDOM:
                stream, cardinality = generate_test_stream(trial.alpha, trial.n, trial.N)

                if STORE_STREAM:
                    with open(f"datasets/stream_{FILENAME}.txt", "w") as f:
                        for value in stream:
                            f.write(f"{value}\n")
            else:
                raise ValueError(f"Dataset {trial.dataset} not supported")

            estimates, extra_params = run_trial(trial, stream, trial.repetitions)

            estimated_cardinality = np.mean(estimates)
            estimate_stddev = np.std(estimates)

            rk_avg = np.mean(extra_params.get("rk") or [])
            rk_stddev = np.std(extra_params.get("rk") or [])

            with open(f"out/{FILENAME}.csv", "a", newline="") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "algorithm", "dataset", "cardinality", "avg_estimate",
                        "filename", "zipf_n", "zipf_N", "zipf_alpha", "zipf_nN_ratio",
                        "zipf_card_ratio", "hll_b", "bias_correction", "range_correction",
                        "hash_family", "std_estimate", "rec_k", "rec_rk_avg", "rec_rk_std",
                    ],
                )
                writer.writerow({
                    "algorithm": trial.estimator,
                    "dataset": trial.dataset,
                    "filename": trial.filename,
                    "cardinality": cardinality,
                    "avg_estimate": estimated_cardinality,
                    "std_estimate": estimate_stddev,
                    "zipf_n": trial.n,
                    "zipf_N": trial.N,
                    "zipf_nN_ratio": trial.n / trial.N,
                    "zipf_alpha": trial.alpha,
                    "zipf_card_ratio": cardinality / trial.N,
                    "hll_b": trial.b,
                    "rec_k": trial.k,
                    "bias_correction": trial.bias_correction,
                    "range_correction": trial.range_correction,
                    "hash_family": trial.hash_family,
                    "rec_rk_avg": rk_avg,
                    "rec_rk_std": rk_stddev,
                })

    if args.operation == "plot" or args.plot:
        regular_plot(args)
        # error_plots(args)


def regular_plot(args: Namespace):
    plotter = Plotter(f"out/{args.filename}.csv")
    plotter.plot_n_lines(
        args.x,
        args.y,
        args.title,
        group_by="hash_family",
        y_alt="cardinality",
        labels=["xxHash32", "CRC32", "SHA256", "MD5"],
    )


def error_plots(args: Namespace):
    x_values = defaultdict(list)
    y_values = defaultdict(list)
    cardinalities = []
    with open(f"out/{FILENAME}.csv", "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            x_values[row["algorithm"]].append(float(row[args.x]))

            y_values[row["algorithm"]].append(float(row[args.y]))
            cardinalities.append(float(row["cardinality"]))

    x_axis = []
    y_axis = []
    mean_y = []
    for group_name, estimations in y_values.items():
        cardinalities_size = len(estimations)
        err = np.abs(np.array(estimations) - np.array(cardinalities[:cardinalities_size])) / np.array(
            cardinalities[:cardinalities_size])
        x_axis.append(group_name)
        y_axis.append(err)
        mean_y.append(np.mean(err))

    plotter = ErrorPlotter("Hash Family", "Error Ratio")
    plotter.add_bar(x_axis, mean_y)
    plotter.show_plot("Mean Error Ratio by Hash Family")

    plotter = ErrorPlotter("REC k", "Error Ratio")
    for i, (group_name, bs) in enumerate(x_values.items()):
        plotter.add_points(bs, y_axis[i], labels=group_name)
    plotter.show_plot("Error ratio vs REC k")


if __name__ == "__main__":
    main()

from collections import defaultdict

import matplotlib.pyplot as plt
import csv


class Plotter:
    def __init__(self, filename):
        self.filename = filename
        self.colors = ['b', 'g', 'r', 'm', 'y', 'c', 'orange', 'brown', 'k']

    def plot(self, x, y, title, y_alt=None, y_err=None, **kwargs):
        xs = []
        ys = []
        y_alts = []
        yerrs = None
        if y_err:
            yerrs = []
        with open(self.filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                xs.append(float(row[x]))
                ys.append(float(row[y]))
                if y_alt:
                    y_alts.append(float(row[y_alt]))
                if y_err:
                    yerrs.append(float(row[y_err]))

        plt.errorbar(xs, ys, fmt='b-o', yerr=yerrs, ecolor='c')
        if y_alt:
            plt.plot(xs, y_alts, 'k--', label="True Cardinality")
        plt.title(title)
        plt.xlabel(x)
        plt.ylabel(y)
        plt.show()

    def plot_n_lines(self, x, y, title, group_by, labels, y_alt=None, y_err=None, **kwargs):
        xs = defaultdict(list)
        ys = defaultdict(list)
        yerrs = defaultdict(list)
        y_alts = defaultdict(lambda: defaultdict(list))
        global_xs = []
        with open(self.filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                xs[row[group_by]].append(float(row[x]))
                ys[row[group_by]].append(float(row[y]))
                if y_err:
                    yerrs[row[group_by]].append(float(row[y_err]))
                if y_alt:
                    global_xs.append(float(row[x]))
                    y_alts[row[group_by]]["x"].append(float(row[x]))
                    y_alts[row[group_by]]["y"].append(float(row[y_alt]))

        for i, group in enumerate(xs.keys()):
            if y_err:
                plt.errorbar(xs[group], ys[group], yerr=yerrs[group], ecolor="k", label=labels[i], color=self.colors[i])
            else:
                plt.plot(xs[group], ys[group], label=labels[i], color=self.colors[i])

        alt_xs = []
        alt_ys = []
        for alts in y_alts.values():
            alt_xs = alts["x"]
            alt_ys = alts["y"]
            break
        plt.plot(alt_xs, alt_ys, 'k--', label="True Cardinality")
        plt.title(title)
        plt.xlabel(x)
        plt.ylabel(y)
        plt.legend()
        plt.show()


class ErrorPlotter:

    def __init__(self, xlabel, ylabel):
        self.fig, self.ax = plt.subplots()
        self.ax.set_xlabel(xlabel)
        self.ax.set_ylabel(ylabel)
        self.colors = ['b', 'g', 'r', 'm', 'y', 'c', 'orange', 'brown', 'k']
        self.added_idx = 0

    def add_bar(self, x, y, labels=None, color=None):
        if color is None:
            color = self.colors[self.added_idx]
        self.ax.bar(x, y, 0.6, color=color, label=labels)
        self.added_idx += 1

    def add_points(self, x, y, labels=None, color=None):
        if color is None:
            color = self.colors[self.added_idx]
        self.ax.plot(x, y, "o-", color=color, label=labels)
        self.added_idx += 1

    def show_plot(self, title="Mean Error vs "):
        self.ax.set_title(title)
        self.ax.legend()
        plt.show()
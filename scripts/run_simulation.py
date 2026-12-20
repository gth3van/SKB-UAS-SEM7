"""Run the experiments with the saved controller gains and regenerate the plots."""
import argparse
import webbrowser

from scripts import experiments, plots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="open the nominal plot")
    args = parser.parse_args()

    print("Menjalankan simulasi dengan parameter pengendali tersimpan...", flush=True)
    experiments.main()
    plots.main()

    nominal_plot = plots.FIG / "nominal.png"
    print(f"Grafik nominal tersimpan di {nominal_plot}")
    if args.open and not webbrowser.open(nominal_plot.resolve().as_uri()):
        print("Buka results/figures/nominal.png dari Explorer VS Code.")


if __name__ == "__main__":
    main()

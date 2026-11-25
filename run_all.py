"""Execute A -> B -> C -> D -> E -> F -> G -> H -> I and export portable HTML reports. Run from any directory."""
from pathlib import Path
import argparse
import ast
import os
import sys
import time
import traceback
import nbformat
from nbconvert import HTMLExporter
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from IPython.display import display

ROOT = Path(__file__).resolve().parent


def execute(notebook, path):
    """Execute sequential Python cells with rich output, without a background server."""
    namespace = {"display": display, "__name__": "__main__"}
    shell = InteractiveShell.instance()
    import matplotlib
    matplotlib.use("module://matplotlib_inline.backend_inline")
    from matplotlib_inline.backend_inline import flush_figures, configure_inline_support
    configure_inline_support(shell, "module://matplotlib_inline.backend_inline")
    count = 0
    for index, cell in enumerate(notebook.cells):
        if cell.cell_type != "code":
            continue
        count += 1
        print(f"  Cell {index + 1}", flush=True)
        error = None
        with capture_output() as captured:
            try:
                tree = ast.parse(cell.source)
                last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
                exec(compile(tree, str(path), "exec"), namespace)
                if last is not None:
                    value = eval(compile(ast.Expression(last.value), str(path), "eval"), namespace)
                    if value is not None:
                        display(value)
                flush_figures()
            except Exception as exc:
                error = exc
                traceback.print_exc()
        cell.execution_count = count
        cell.outputs = []
        for name in ["stdout", "stderr"]:
            value = getattr(captured, name)
            if value:
                cell.outputs.append(nbformat.v4.new_output("stream", name=name, text=value))
                print(value, end="", flush=True)
        for output in captured.outputs:
            cell.outputs.append(nbformat.v4.new_output("display_data", data=output.data, metadata=output.metadata))
        if error is not None:
            cell.outputs.append(nbformat.v4.new_output("error", ename=type(error).__name__, evalue=str(error), traceback=[]))
            nbformat.write(notebook, path)
            raise error


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=["A", "B", "C", "D", "E", "F", "G", "H", "I"])
    args = parser.parse_args()
    os.chdir(ROOT / "code")
    sys.path.insert(0, str(ROOT / "code"))
    for label, filename in [("A", "1_build_momentum.ipynb"), ("B", "2_strategies.ipynb"), ("C", "3_skewt.ipynb"), ("D", "4_costs_hedging_capacity.ipynb"), ("E", "5_crash_hedge_significance.ipynb"), ("F", "6_crowding_reversal.ipynb"), ("G", "7_borrow_robustness.ipynb"), ("H", "8_crash_model_winners.ipynb"), ("I", "9_final_framework.ipynb")]:
        if args.only and args.only != label:
            continue
        start = time.time()
        print(f"Executing {label}: {filename}", flush=True)
        path = ROOT / "code" / filename
        notebook = nbformat.read(path, as_version=4)
        execute(notebook, path)
        nbformat.write(notebook, path)
        html, _ = HTMLExporter().from_notebook_node(notebook)
        (ROOT / "result" / f"Notebook_{label}_corrected.html").write_text(html, encoding="utf-8")
        print(f"Completed {label} in {time.time()-start:.1f}s", flush=True)


if __name__ == "__main__":
    main()

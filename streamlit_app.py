# streamlit_app.py
import streamlit as st
import importlib
import pkgutil
import inspect
import types
import pandas as pd
import json
from typing import Any, Callable

st.set_page_config(page_title="Jupiter", layout="wide")

# ---------- Utilities ----------
def safe_import(package_name: str):
    try:
        pkg = importlib.import_module(package_name)
        return pkg, None
    except Exception as e:
        return None, str(e)

def list_package_modules(pkg: types.ModuleType):
    """Return list of (module_name, module) for submodules in a package if possible."""
    results = []
    try:
        prefix = pkg.__name__ + "."
        for finder, name, ispkg in pkgutil.walk_packages(pkg.__path__, prefix):
            try:
                mod = importlib.import_module(name)
                results.append((name, mod))
            except Exception:
                # skip modules that fail to import
                continue
    except Exception:
        # Not a package or no __path__
        pass
    return results

def discover_callables(module: types.ModuleType):
    """Return a dict of callable_name -> callable for top-level callables in a module."""
    callables = {}
    for name, obj in inspect.getmembers(module):
        if inspect.isfunction(obj) or inspect.isclass(obj):
            # skip private/internal names
            if name.startswith("_"):
                continue
            callables[name] = obj
    return callables

def render_object(obj: Any):
    """Render common object types in Streamlit."""
    if isinstance(obj, pd.DataFrame):
        st.dataframe(obj)
    elif isinstance(obj, (list, dict, tuple, set)):
        st.json(obj)
    else:
        st.write(obj)

def parse_simple_arg(value: str):
    """Try to parse a simple argument from string input (int, float, json, str)."""
    if value is None or value == "":
        return None
    # try int
    try:
        return int(value)
    except Exception:
        pass
    # try float
    try:
        return float(value)
    except Exception:
        pass
    # try json
    try:
        return json.loads(value)
    except Exception:
        pass
    # fallback to string
    return value

# ---------- App UI ----------
st.title("🚀 Jupiter — Streamlit Interface")
st.write("This app attempts to adapt to the `jupiter` package in this repository. If the package isn't present, use the Data Explorer or upload files to experiment.")

sidebar = st.sidebar
sidebar.header("Navigation")
page = sidebar.selectbox("Choose a page", ["Home", "Module Explorer", "Data Explorer", "Model Runner", "Logs"])

# ---------- Home ----------
if page == "Home":
    st.header("Home")
    st.markdown(
        """
        **What this app does**
        - Tries to import a `jupiter` package and discover modules and functions.
        - Lets you run simple functions interactively.
        - Provides a CSV data explorer for quick inspection.
        - Provides a generic model runner area for common ML workflows (if models exist).
        """
    )
    pkg, err = safe_import("jupiter")
    if pkg:
        st.success("Imported `jupiter` package successfully.")
        st.write("Package name:", pkg.__name__)
        if hasattr(pkg, "__version__"):
            st.write("Version:", getattr(pkg, "__version__"))
    else:
        st.warning("Could not import `jupiter` package.")
        st.write("Import error:", err)
        st.info("If your project uses a different package name or has no package, use the Module Explorer to inspect files or the Data Explorer to upload CSVs.")

# ---------- Module Explorer ----------
elif page == "Module Explorer":
    st.header("Module Explorer")
    pkg, err = safe_import("jupiter")
    if not pkg:
        st.warning("`jupiter` package not found. You can still upload a Python file to inspect or change the package name below.")
        alt_pkg_name = st.text_input("Alternative package/module name to try importing", value="")
        if alt_pkg_name:
            pkg, err = safe_import(alt_pkg_name)
            if pkg:
                st.success(f"Imported `{alt_pkg_name}` successfully.")
            else:
                st.error(f"Failed to import `{alt_pkg_name}`: {err}")
    if pkg:
        st.subheader("Discovered modules")
        modules = list_package_modules(pkg)
        if not modules:
            st.info("No submodules discovered via pkgutil.walk_packages. Showing top-level attributes instead.")
            top_level = [(pkg.__name__, pkg)]
            modules = top_level
        module_names = [m[0] for m in modules]
        selected = st.selectbox("Select a module", module_names)
        selected_mod = None
        for name, mod in modules:
            if name == selected:
                selected_mod = mod
                break
        if selected_mod:
            st.write("Module:", selected_mod.__name__)
            st.write("Docstring:")
            st.text(selected_mod.__doc__ or "No docstring available.")
            callables = discover_callables(selected_mod)
            if not callables:
                st.info("No public functions or classes discovered in this module.")
            else:
                st.subheader("Callables")
                callable_name = st.selectbox("Choose a callable to inspect/run", ["-- none --"] + list(callables.keys()))
                if callable_name and callable_name != "-- none --":
                    obj = callables[callable_name]
                    st.write("Type:", "Class" if inspect.isclass(obj) else "Function")
                    st.write("Signature:")
                    try:
                        sig = inspect.signature(obj)
                        st.code(str(sig))
                    except Exception:
                        st.write("Signature not available.")
                    st.write("Docstring:")
                    st.text(obj.__doc__ or "No docstring.")
                    st.markdown("**Run callable (simple mode)**")
                    # Build simple args UI based on signature parameters
                    params = []
                    try:
                        sig = inspect.signature(obj)
                        for i, (pname, p) in enumerate(sig.parameters.items()):
                            if p.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                                # skip varargs for simple UI
                                continue
                            default = "" if p.default is inspect._empty else str(p.default)
                            val = st.text_input(f"Arg `{pname}` (simple parse)", value=default, key=f"arg_{callable_name}_{pname}")
                            params.append((pname, val))
                    except Exception:
                        st.info("Could not introspect parameters; will attempt to call without args.")
                        params = []
                    if st.button("Run"):
                        # parse args
                        parsed_args = []
                        kwargs = {}
                        for pname, sval in params:
                            parsed = parse_simple_arg(sval)
                            kwargs[pname] = parsed
                        try:
                            result = None
                            if inspect.isclass(obj):
                                # instantiate with kwargs if possible
                                instance = obj(**{k: v for k, v in kwargs.items() if v is not None})
                                st.write("Instantiated class. Showing repr():")
                                st.write(repr(instance))
                                # if class has a callable 'run' or 'predict', offer to call it
                                for method_name in ("run", "predict", "transform", "fit"):
                                    if hasattr(instance, method_name) and callable(getattr(instance, method_name)):
                                        if st.checkbox(f"Call instance.{method_name}() now"):
                                            try:
                                                out = getattr(instance, method_name)()
                                                render_object(out)
                                            except Exception as e:
                                                st.error(f"Error calling {method_name}: {e}")
                                result = instance
                            else:
                                result = obj(**{k: v for k, v in kwargs.items() if v is not None})
                                st.write("Function returned:")
                                render_object(result)
                        except Exception as e:
                            st.error(f"Error running callable: {e}")

# ---------- Data Explorer ----------
elif page == "Data Explorer":
    st.header("Data Explorer")
    st.write("Upload a CSV to preview, filter, and visualize basic stats.")
    uploaded = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            st.success("CSV loaded.")
            st.subheader("Preview")
            st.dataframe(df.head(200))
            st.subheader("Summary")
            st.write(df.describe(include="all").transpose())
            st.subheader("Column selector")
            cols = st.multiselect("Columns to show", df.columns.tolist(), default=df.columns.tolist()[:5])
            if cols:
                st.dataframe(df[cols].head(200))
            st.subheader("Quick plot")
            numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
            if numeric_cols:
                x = st.selectbox("X (numeric)", numeric_cols)
                y = st.selectbox("Y (numeric)", numeric_cols, index=min(1, len(numeric_cols)-1))
                chart_type = st.selectbox("Chart type", ["line", "area", "bar", "scatter"])
                if st.button("Plot"):
                    if chart_type == "scatter":
                        st.altair_chart(
                            (pd.DataFrame(df)[[x, y]].dropna()).plot(kind="scatter", x=x, y=y).get_figure(),
                            use_container_width=True,
                        )
                    else:
                        st.line_chart(df[[x, y]])
            else:
                st.info("No numeric columns detected for plotting.")
        except Exception as e:
            st.error(f"Failed to read CSV: {e}")
    else:
        st.info("No CSV uploaded. You can also drag-and-drop a CSV file here.")

# ---------- Model Runner ----------
elif page == "Model Runner":
    st.header("Model Runner")
    st.write("This page is a generic interface for models or inference functions found in the repository.")
    pkg, err = safe_import("jupiter")
    model_candidates = []
    if pkg:
        modules = list_package_modules(pkg)
        for name, mod in modules:
            for obj_name, obj in discover_callables(mod).items():
                # heuristics: names containing 'model', 'predict', 'inference', 'pipeline'
                lname = obj_name.lower()
                if any(k in lname for k in ("model", "predict", "inference", "pipeline", "serve")):
                    model_candidates.append((f"{name}.{obj_name}", obj))
    # also try top-level jupiter attributes
    if pkg:
        for name, obj in inspect.getmembers(pkg):
            if inspect.isfunction(obj) or inspect.isclass(obj):
                lname = name.lower()
                if any(k in lname for k in ("model", "predict", "inference", "pipeline", "serve")):
                    model_candidates.append((f"{pkg.__name__}.{name}", obj))
    if not model_candidates:
        st.info("No obvious model/inference callables discovered. You can still upload a model file or use Module Explorer to find functions.")
    else:
        names = [n for n, _ in model_candidates]
        sel = st.selectbox("Select model/inference callable", names)
        sel_obj = None
        for n, o in model_candidates:
            if n == sel:
                sel_obj = o
                break
        if sel_obj:
            st.write("Selected:", sel)
            st.write("Docstring:")
            st.text(sel_obj.__doc__ or "No docstring.")
            # simple input for text or JSON
            input_type = st.radio("Input type", ["Text", "JSON", "CSV file"])
            input_value = None
            if input_type == "Text":
                input_value = st.text_area("Input text")
            elif input_type == "JSON":
                input_value = st.text_area("Input JSON")
            else:
                uploaded = st.file_uploader("Upload CSV for batch inference", type=["csv"])
                if uploaded:
                    try:
                        input_value = pd.read_csv(uploaded)
                        st.write("Preview of uploaded CSV:")
                        st.dataframe(input_value.head())
                    except Exception as e:
                        st.error(f"Failed to read CSV: {e}")
                        input_value = None
            if st.button("Run inference"):
                try:
                    if isinstance(input_value, pd.DataFrame):
                        out = sel_obj(input_value)
                    else:
                        # try to parse JSON if requested
                        if input_type == "JSON":
                            parsed = None
                            try:
                                parsed = json.loads(input_value) if input_value else None
                            except Exception:
                                st.warning("Invalid JSON; passing raw string.")
                                parsed = input_value
                            out = sel_obj(parsed)
                        else:
                            out = sel_obj(input_value)
                    st.subheader("Output")
                    render_object(out)
                except Exception as e:
                    st.error(f"Error running inference: {e}")

# ---------- Logs ----------
elif page == "Logs":
    st.header("Logs")
    st.write("This area can be used to show runtime logs or messages.")
    st.info("No centralized logging configured. If your project writes logs to a file, upload it below to view.")
    uploaded = st.file_uploader("Upload a log file (txt)", type=["txt", "log"])
    if uploaded:
        try:
            text = uploaded.read().decode("utf-8", errors="replace")
            st.text_area("Log contents", value=text, height=400)
        except Exception as e:
            st.error(f"Failed to read log file: {e}")

# ---------- Footer ----------
st.markdown("---")
st.caption("If the `jupiter` package uses a different name or structure, update the import name in this app or use Module Explorer to inspect modules.")

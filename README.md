# `dict2tex` - Converting parameter dictionaries to LaTeX code

## Purpose

Computational science often deals with mathematical models specified by large sets of parameters. In simulation research, it is common to store information on these parameters in dictionaries mapping parameter names to parameter values, occasionally supplemented by information on physical units and other properties. When documenting models in scientific manuscripts, information on model parameters is typically copied and pasted into the manuscript source code -- a process which is highly error prone and inefficient, in particular, when adjusting parameter values during manuscript production or in the review process. To improve the efficiency, correctness and reproducibility of computational science, it is therefore desirable to base both 

* model documentation, and 
* model implementation 

on identical sources. This is an easy task, provided information on model parameters is stored in dictionaries such as

```json
{
    "N": {
        "latex": "$N$",
        "value": 10000,
        "unit": "",
        "description": "network size",
        "section": "network"
    },
    "dt": {
        "latex": "$\\Delta{}t$",
        "value": 0.125,
        "unit": "ms",
        "description": "simulation time resolution",
        "section": "simulation"
    },
}
```

Here, each parameter (such as `N` or `dt`) is not only connected to a `value` and a physical `unit`, but also to a descriptor explaining the meaning of the parameter (`description`), LaTeX code for typesetting parameters in LaTeX (`latex`), as well as a specification of the parameter type (`section`).

`dict2tex.py` contains a set of python functions that help to automate the conversion of such parameter dictionaries into LaTeX code used for preparing manuscripts. Two typical use cases are automatically generated parameter tables ([example](https://doi.org/10.1371/journal.pcbi.1007790.s002)), and automatically generated files containing LaTeX macros, such as

```tex
macros.tex:
...
\def\PN{\ensuremath{N} }           %% network size
...
\def\Pdt{\ensuremath{\Delta{}t} }  %% simulation time resolution
...
```

## Installation

1. Clone this repository:

    ```console
    git clone https://github.com/tomtetzlaff/dict2tex.git
    ```
    
    or
    
    ```console
    git clone git@github.com:tomtetzlaff/dict2tex.git
    ```

2. Enter the source directory:

    ```console
    cd dict2tex
    ```

3. Install the python module:

    ```console
    pip install .
    ```

    or

    ```console
    python setup.py install
    ```

## Usage

After the installation, `dict2tex` can be imported in python using

```python
import dict2tex
```

The two main functions are

* `dict2tex.tex_macros()`: Creates LaTeX code for parameter macro definitions.
* `dict2tex.tex_table()`: Creates LaTeX code for a parameter table.

See the python documentation of these functions (`help()`) for a detailed description.

The contents and style of the parameter tables and LaTeX macros are configurable. See `example/example.py` and `example/config.yml`.

### Parameter ranges and defaults

Use `value` for the setting used in a particular run. You can also supply a
`default` and a `range` independently of that setting.

```json
{
    "dt": {
        "latex": "$\\Delta t$",
        "value": 0.125,
        "default": 0.1,
        "range": [0.05, 0.5],
        "unit": "ms",
        "description": "simulation time resolution",
        "section": "simulation"
    }
}
```

Select the columns and the matching section in the table configuration.
Use a four-column `longtable` in the LaTeX document for this example.

```yaml
params_table_columns:
- field: latex
  title: Parameter
- field: [value, unit]
  title: Value
- field: [default, unit]
  title: Default
- field: [range, unit]
  title: Range

params_table_sections:
- section: simulation
```

The range is a closed interval given by two finite numbers, lower bound first.
Here it renders as `$[0.05,\,0.5]$` followed by the unit. A list in `value`
remains a list. Defaults use the same formatting as values.

If a parameter omits `range` or `default`, or sets it to `null`, that field
and its immediately following unit are left blank. Existing table layouts
need no changes unless you choose to display these fields.

## Example

The example in the `example` folder demonstrates how to generate customized LaTeX macros and parameter tables from a toy parameter set. The full example can be run by executing

```console
cd example
make
```

which produces the pdf file `example.pdf`.

### File description
#### Sources
* `create_params_file.py`: Creates a mock-up parameter set and stores it in `params.json`.
* `example.py`: Loads `params.json` and converts it to LaTeX code for parameter tables and macro definitions.
* `example.tex`: LaTeX main manuscript importing `macros.tex`, `macros_table.tex`, and `parameter_table.tex`.
* `config.yml`: Configuration file used to specify table contents and style, macro names, and file names.

#### Targets
* `example.pdf`: Final pdf document containing examples of parameter and macro tables, as well as text based on automatically generated macro definitions.
* `parameter_table.tex`: LaTeX file containing a parameter table. Included in `example.tex`.
* `macros.tex`: LaTeX file containing macro definitions. Included in `example.tex`.
* `macros_table.tex`: LaTeX file containing a table showing macro definitions. Included in `example.tex`.


## Requirements
The code and the example have been tested with `python 3.9`, and depend only on basic python packages such as `json`, `numpy`, and `yaml`.

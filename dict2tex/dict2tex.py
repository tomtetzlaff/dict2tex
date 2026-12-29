"""
Collection of functions used to convert parameter dictionaries into LaTeX code.

(Tom Tetzlaff, 2022)

"""

from math import isfinite as _isfinite
from numbers import Real as _Real

import numpy as np

##################################################


def load_parameters_from_json(filename):
    """
    Reads parameter data from json file into a python dictionary.

    Arguments:
    ----------
    filename: str
    Name of json file containing parameter definitions.

    Returns:
    --------
    pars: dict
    Parameter dictionary.

    """

    import json

    with open(filename, "r") as fp:
        pars = json.load(fp)

    return pars


##################################################


def get_section_subdict(pardict, section):
    """
    Extracts all entries from the parameter dictionary pardict corresponding to a given section.

    Arguments:
    ----------
    pardict: dict
    Parameter dictionary.

    section: str
    Section name.

    Returns:
    --------
    subdict: dict
    Dictionary containing subset of parameters with matching section.
    """

    subdict = {}
    for k in pardict:
        if pardict[k]["section"] == section:
            subdict[k] = pardict[k]
    return subdict


##################################################


# def tex_table_header(texfile,table_columns,table_column_widths=None):
def tex_table_header(texfile, table_columns):
    """
    Creates header of the LaTeX table.

    Arguments:
    ----------
    texfile: str
    Name of the target LaTeX file.

    table_columns: list(dict)
    List of dictionaries defining table columns (field and title).

    #table_column_widths: list(float) or None
    #List of relative columns widths. If None, column widths are automatically chosen by LaTeX.

    Returns:
    --------
    -

    """

    n_columns = len(table_columns)

    f = open(texfile, "w")

    # if table_column_widths == None:
    #     f.write(r"\begin{tabular}{|%s}" % (n_columns*"l|") + "\n")
    # else:

    #     if len(table_column_widths) != n_columns:
    #         raise Exception("Number of elements in 'table_column_widths' must match number of columns.")

    #     table_column_widths_norm = np.array(table_column_widths)/np.sum(table_column_widths)

    #     table_format_str = r"|"
    #     for w in table_column_widths_norm:
    #         table_format_str += r"p{%.3f\linewidth}|" % (w)

    #     f.write(r"\begin{tabular}{%s}" % (table_format_str) + "\n")

    # f.write(r"\hline" + "\n")

    for c in range(n_columns):
        f.write(r"\textbf{%s}" % (table_columns[c]["title"]))  ## column title
        if c < n_columns - 1:
            f.write(r"  &  ")  ## column separator

    f.write(r"\\" + "\n")
    f.write(r"\endhead" + "\n")
    f.write(r"\hline" + "\n")
    f.close()


def tex_table_footer(texfile):
    """
    Creates footer of the LaTeX table.

    Arguments:
    ----------
    texfile: str
    Name of the LaTeX file.

    Returns:
    --------
    -

    """

    f = open(texfile, "a")
    f.write(r"\end{tabular}\\" + "\n")
    f.close()


##################################################
def tex_table_core(
    pars,
    tex_file,
    table_columns,
    table_sections,
    section_text_color,
    section_title_color,
    macro_prefix="P",
):
    """
    Generates LaTeX code for a parameter table composed of several sections.

    Arguments:
    ----------
    pars: dict
    Parameter dictionary (containing all parameter sections).

    texfile: str
    Name of the target LaTeX file.

    table_columns: list(dict)
    List of dictionaries defining table columns (field and title).

    table_sections: list(dict)
    List of dictionaries defining table sections to be printed, section titles, and text color.

    section_text_color: str

    section_title_color: str


    macro_prefix: str
    Prefix used for LaTeX macro names.

    Returns:
    --------
    -

    """

    for cs in range(len(table_sections)):
        section = table_sections[cs]["section"]
        if "title" in table_sections[cs].keys():
            section_title = table_sections[cs]["title"]
        else:
            section_title = None
        if "color" in table_sections[cs].keys():
            section_color = table_sections[cs]["color"]
        else:
            section_color = section_text_color
        if "title_color" in table_sections[cs].keys():
            section_title_color = table_sections[cs]["title_color"]
        else:
            section_title_color = section_title_color
        pars_section = get_section_subdict(pars, section)

        tex_subtable(
            pars_section,
            section_title,
            table_columns,
            tex_file,
            section_color,
            section_title_color,
            macro_prefix,
        )


##################################################


def tex_subtable(
    pars_section,
    section_title,
    table_columns,
    texfile,
    color="black",
    section_title_color="lightgray",
    macro_prefix="P",
):
    """
    Generates LaTeX code for a subtable describing a parameter section.

    Arguments:
    ----------
    pars_section: dict
    Parameter subdictionary corresponding to the specified parameter section.

    section_title: str
    (Sub-)table header.

    table_columns: list(dict)
    List of dictionaries defining table columns (field and title).

    texfile: str
    Name of the target LaTeX file.

    color: str
    LaTeX color used for the corresponding text (optional; default: 'black').

    section_title_color: str
    Background color of section title (optional; default: 'lightgray').

    macro_prefix: str
    Prefix used for LaTeX macro names.

    Returns:
    --------
    -

    """

    n_columns = len(table_columns)

    with open(texfile, "a") as f:
        if section_title is not None:
            f.write(
                r"\multicolumn{%d}{|>{\columncolor{%s}}c|}{\textbf{%s}}\\"
                % (n_columns, section_title_color, section_title)
                + "\n"
            )
            f.write(r"\hline" + "\n")

        for key, parameter in pars_section.items():
            cells = [
                _tex_cell(key, parameter, column["field"], color, macro_prefix)
                for column in table_columns
            ]
            f.write("  &  ".join(cells) + r"\\" + "\n")
            f.write(r"\hline" + "\n")


def _tex_cell(key, parameter, fields, color, macro_prefix):
    """Format a single field or a group such as [range, unit]."""
    if not isinstance(fields, list):
        fields = [fields]

    parts = []
    for index, field in enumerate(fields):
        # Omit an optional field and its associated unit together.
        source = fields[index - 1] if field == "unit" and index else field
        if source in ("range", "default") and parameter.get(source) is None:
            continue

        value = key if field in ("key", "macro") else parameter[field]
        prefix = macro_prefix if field == "macro" else ""
        text = convert_field_to_tex_string(value, field, prefix=prefix)
        parts.append(r"{\noindent\color{%s}{}%s}" % (color, text))

    return r"\,".join(parts)


##################################################


# def tex_table(pars,params_tex_file,table_columns,table_column_widths,table_sections,section_text_color='black',section_title_color='lightgray',macro_prefix='P'):
def tex_table(
    pars,
    params_tex_file,
    table_columns,
    table_sections,
    section_text_color="black",
    section_title_color="lightgray",
    macro_prefix="P",
):
    """
    Creates LaTeX code for a parameter table from parameter definitions stored in a python dictionary, ad writes it to file.

    Arguments:
    ----------
    pars: dict
    Parameter dictionary.

    params_tex_file: str
    Name of the target LaTeX file containing parameter table.

    table_columns: list(dict)
    List of dictionaries defining table columns (field and title).
    Optional 'range' and 'default' fields are blank when absent. A range is
    a pair of finite numbers [lower, upper]. Defaults are formatted like values.

    #table_column_widths: list(float) or None
    #List of relative columns widths. If None, column widths are automatically chosen by LaTeX.

    table_sections: list(dict)
    List of dictionaries defining table sections to be printed, section titles, and text color.

    section_text_color: str
    LaTeX color for text fonts in table (optional; default: "black").

    section_title_color: str
    LaTeX background color for subtable title (optional; default: "lightgray").

    macro_prefix: str
    Prefix used for LaTeX macro names (optional; default: "P").

    Returns:
    --------
    -

    """

    #### prepare table and set table header
    # tex_table_header(params_tex_file, table_columns, table_column_widths)
    tex_table_header(params_tex_file, table_columns)

    #### print core of the table for all sections
    tex_table_core(
        pars,
        params_tex_file,
        table_columns,
        table_sections,
        section_text_color,
        section_title_color,
        macro_prefix=macro_prefix,
    )
    #### close table
    # tex_table_footer(params_tex_file)


##################################################


def _range_bound_to_tex(bound):
    """Keep distinct endpoints distinct, including in scientific notation."""
    number, _, power = str(bound).partition("e")
    if power:
        return r"%s \times 10^{%d}" % (number, int(power))
    return number


def convert_field_to_tex_string(field, field_type, prefix=""):
    """
    Converts a given parameter field into an appropriate LaTeX string with type dependent formatting.

    Arguments:
    ----------
    field: int, float, str, bool or lists thereof
    Parameter field to be converted to LaTeX string.

    field_type: str
    Type of the parameter field, such as 'value', 'default', 'range', 'unit',
    'description', 'section', 'key', 'macro'.

    prefix: str
    Prefix to be used for macros (optional; default: '').

    Returns:
    --------
    field_str: str
    LaTeX string.

    """

    if field_type == "range":
        if (
            not isinstance(field, (list, tuple))
            or len(field) != 2
            or not all(
                isinstance(x, _Real) and not isinstance(x, bool) and _isfinite(x)
                for x in field
            )
            or field[0] > field[1]
        ):
            raise ValueError("range must contain two finite numbers with lower <= upper")
        return r"$[%s,\,%s]$" % tuple(_range_bound_to_tex(x) for x in field)

    if field_type == "default":
        field_type = "value"

    # math mode for numerical values, simple string else
    if (
        field_type == "value"
        and type(field) != str
        and type(field) != bool
        and type(field) != list
    ):
        field_str = r"$%g$" % field

    # replace "_" in string values
    elif field_type == "value" and type(field) == str:
        field_str = r"%s" % (field)
        field_str = field_str.replace("_", "\_")  ## texify underscores "_'

    #    if field_type == 'value' and type(field)!=str and type(field)!=bool:
    #        print(field)
    #        field_str = r"$%g$" % field

    # math mode for boolean values, simple string else
    # if field_type == 'value' and type(field)==bool:
    #    field_str = r"%s" % field

    # verbatim (typewriter) for keys
    elif field_type == "key":
        field_str = r"\verb+%s+" % field

    # verbatim for macros, remove characters such as "_", add prefixes, e.g., "\P"
    elif field_type == "macro":
        field_str = r"\verb+\%s%s+" % (prefix, field)
        field_str = field_str.replace("_", "")  ## remove underscores "_'

    # verbatim for string values
    # elif field_type == 'value' and type(field)==str:
    #     field_str = r"\verb+%s+" % (field)

    # replace "_" in description
    elif field_type == "description" and type(field) == str:
        field_str = r"%s" % (field)
        field_str = field_str.replace("$$", "")  ## remove obsolete $'s

    # no special formatting if
    # field_type == 'unit': string, or
    # field_type == 'description': string

    else:
        field_str = r"%s" % (field)

    return field_str


##################################################


def tex_macros(pars, macros_tex_file, macros_prefix="P"):
    """
    Creates LaTeX code for parameter macro definitions from parameter definitions stored in a python dictionary, and writes it to file.

    Note: LateX macros names match the key names in the parameter dictionary,
    with prefix macros_prefix added to avoid collisions with existing LaTeX function names.
    Underscores "_" are removed from macros names.

    Arguments:
    ----------
    pars: dict
    Parameter dictionary.

    macros_tex_file: str
    Name of the target LaTeX file containg macro definitions.

    macros_prefix: str
    Prefix used for LaTeX macro names (optional; default: 'P').

    Returns:
    --------
    -

    """

    f = open(macros_tex_file, "w")
    for key in pars:

        key_str = r"%s" % key
        key_str = key_str.replace("_", "")  ## remove underscores "_'

        name_str = pars[key]["latex"]
        name_str = name_str.replace("$", "")  ## remove dollar signs

        ## macro_prefix added to avoid collision with existing latex function names
        # f.write(r"\newcommand{\P%s}{\ensuremath{%s}}     %%%% %s" % (key_str,name_str,pars[key]['description']) + "\n")
        f.write(
            r"\def\%s%s{\ensuremath{%s} }     %%%% %s"
            % (macros_prefix, key_str, name_str, pars[key]["description"])
            + "\n"
        )

    f.close()


##################################################

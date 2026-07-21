import json
from tree_sitter import Parser, Language
import tree_sitter_python as tspython

from typing import Any, Dict, List



class Finding:
    def __init__(self, check_id, path, start, end, extra_message, extra_severity, extra_metavars=None, extra_metadata=None, extra_fix=None):
        self.check_id = check_id
        self.path = path
        self.start = start
        self.end = end
        self.extra_message = extra_message
        self.extra_severity = extra_severity
        self.extra_metavars = extra_metavars
        self.extra_metadata = extra_metadata
        self.extra_fix = extra_fix


def _load_json_data(json_file: str) -> Dict[str, Any]:
    """Load and validate the top-level JSON structure."""
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Expected the JSON content to be an object.")

    return data


def status_generator(json_file: str) -> str:
    """
    The json file can have two lists nested in it one is results and the other is errors.Based on this
    results - full,errors - full : status is PARTIAL
    results - full,errors - empty : status is OK
    results - empty,errors - full : status is FAILED
    results - empty,errors - empty : status is CLEAN
    args:
        json_file (str): The path to the JSON file containing the findings.
    returns:
        str: The status of the findings.
    """
    data = _load_json_data(json_file)
    results = data.get("results", [])
    errors = data.get("errors", [])

    if not isinstance(results, list):
        raise ValueError("'results' must be a list if present.")
    if not isinstance(errors, list):
        raise ValueError("'errors' must be a list if present.")

    # results full, errors full -> PARTIAL
    # results full, errors empty -> OK
    # results empty, errors full -> FAILED
    # both empty -> CLEAN
    if len(results) == 0 and len(errors) == 0:
        return "CLEAN"
    if len(results) > 0 and len(errors) == 0:
        return "OK"
    if len(results) == 0 and len(errors) > 0:
        return "FAILED"
    return "PARTIAL"


def parse_findings(json_file: str) -> List[Finding]:
    """
    Parses the findings from a JSON file and populates a class object with relevant fields.
    The fields are of two types: static fields that support the structure, and dynamic fields
    that may be optional depending on the source data.

    args:
        json_file (str): The path to the JSON file containing the findings.
    returns:
        list: A list of class objects populated with the findings.
    """
    data = _load_json_data(json_file)
    results = data.get("results", [])

    if not isinstance(results, list):
        raise ValueError("'results' must be a list if present.")

    findings = []
    for finding_data in results:
        if not isinstance(finding_data, dict):
            continue

        check_id = finding_data.get("check_id")
        path = finding_data.get("path")
        start = finding_data.get("start", {}).get("line")
        end = finding_data.get("end", {}).get("line")

        extra = finding_data.get("extra", {}) or {}
        if not isinstance(extra, dict):
            extra = {}

        extra_message = extra.get("message")
        extra_severity = extra.get("severity")
        extra_metavars = extra.get("metavars")
        extra_metadata = extra.get("metadata")
        extra_fix = extra.get("fix")

        finding = Finding(check_id, path, start, end, extra_message, extra_severity, extra_metavars, extra_metadata, extra_fix)
        findings.append(finding)

    return findings
        
def header_extract(code):
    """takes the source code, and extracts only the headers of functions and ignores the body"""


PY_Language = Language(tspython.language())
parser = Parser(PY_Language)

    

def AST_parser(py_file):

    """takes the give file and parses the whole file into a tree sitter AST"""
    with open(py_file) as f:
        #convert the file to bytes
        content = f.read().encode('utf-8')
        

    PY_Language = Language(tspython.language())
    parser = Parser(PY_Language)
    tree = parser.parse(content)
    
    
    #print(f"Root Node Type: {root_node.type}")  # Outputs: module
    
    return (tree, content)

def find_enclosing_function(tree,start,end):
    """Returns the innermost function containing that range as
    {name, text, start_line, end_line}, or None if it's not inside any function.
    """
    target_start = start - 1  # Convert to 0-based index
    target_end = end - 1      # Convert to 0-based index
    best = None 

    def walk(node):
        nonlocal best #nonlocal allows us to modify the best variable from the enclosing scope
        func_node = None

        if node.type == "function_definition":#this extracts the function name and the start and end line of the function
            func_node = node
        elif node.type == "decorated_definition":#decorators are a special case, we need to look for the function definition inside the decorated definition
            for child in node.children:
                if child.type == "function_definition":
                    func_node = child
                    break

        if func_node:
            start_row, end_row = node.start_point[0], node.end_point[0]
            if start_row <= target_start <= end_row and start_row <= target_end <= end_row:
                span = end_row - start_row
                if best is None or span < best["span"]:
                    name_node = func_node.child_by_field_name("name")
                    best = {
                    "name": name_node.text.decode("utf-8") if name_node else "<unknown>",
                    "text": func_node.text.decode("utf-8"),
                    "start_line": start_row + 1,
                    "end_line": end_row + 1,
                    "span": span,   # <-- store it so the next comparison has something to check
                    }

        for child in node.children:
            walk(child)

    walk(tree.root_node)
    return best
        
"""tree = AST_parser("sample.py")    
print(str(tree.root_node))
print(find_enclosing_function(tree, 9, 9))"""


SIBLING_EXPANSION_COUNT = 3# CAN BE CHANGED BASED ON CONTEXT BUNDLE SIZE
def resolve_target(tree,start,end):
    """This function unifies two kind of possible context extraction. one if enclosing function is found and the other is linear when its None
    """
    enclosing = find_enclosing_function(tree, start,end)
    if enclosing is not None:
        return {
            "name": enclosing["name"],
            "text": enclosing["text"],
            "start_line": enclosing["start_line"],
            "end_line": enclosing["end_line"],
            "kind": "function"
        }
    
    #second linear case handling
    target_start = start - 1  # Convert to 0-based index
    target_end = end - 1      # Convert to 0-based index
    top_level = list(tree.root_node.children)#this extracts all the top level nodes, list comprehension is used to convert the generator to a list
    poi_index = None
    
    for i,node in enumerate(top_level):
        if node.start_point[0] <= target_start <= node.end_point[0] and node.start_point[0] <= target_end <= node.end_point[0]:
            poi_index = i
            break

    if poi_index is None:#handling a very rare exception
        return {
            "name": "<unknown>",
            "text": "",
            "start_line": start,
            "end_line": end,
            "kind": "linear"
        }
    
    lo = max(0, poi_index - SIBLING_EXPANSION_COUNT)#extracts the siblings of the target node
    hi = min(len(top_level), poi_index + SIBLING_EXPANSION_COUNT+1)#extracts the siblings of the target node, +1 is to include the target node
    selected_nodes = top_level[lo:hi]#extracts the siblings of the target node

    text = "\n".join([node.text.decode("utf-8") for node in selected_nodes])#this extracts the text of the selected nodes
    return {
        "name": "<unknown>",
        "text": text,
        "start_line": selected_nodes[0].start_point[0] + 1,  # Convert back to 1-based index
        "end_line": selected_nodes[-1].end_point[0] + 1,
        "kind": "linear"
    }


def _get_header_text(func_node, source_lines):
    """
    Extracts just the signature line(s) of a function -- from 'def'
    upto and including the ':' -- without the body
    """
    start_row = func_node.start_point[0]
    body_node = func_node.child_by_field_name("body")
    if body_node is not None:
        header_end_row = body_node.start_point[0]
    else:
        header_end_row = func_node.end_point[0]
    header_lines = source_lines[start_row:header_end_row]
    return "\n".join(header_lines).rstrip()


def build_file_skeleton(tree, source_bytes, exclude_start,exclude_end):
    """
    Walks the file's YOP=LEVEL nodes only and builds a skeleton

    - function/decorated_definition (not the excluded target) -> header only
    - class_definition -> class line + method headers (one level deep)
    - anything else (imports, assignments, if __name__ blocks, etc.) -> full text
     - the excluded target range -> skipped entirely (already shown in full
        elsewhere as the target text)

    """
    source_lines = source_bytes.decode("utf-8").splitlines()
    exclude_start = max(0, exclude_start - 1)
    exclude_end = max(0, exclude_end - 1)

    skeleton_parts =[]

    for node in tree.root_node.children:
        start_row, end_row = node.start_point[0], node.end_point[0]#initialises the
        #skipping the target span entirely
        
        if start_row <= exclude_end and exclude_start <= end_row:
            continue

        func_node = None
        if node.type == "function_definition":
            func_node = node
        elif node.type == "decorated_definition":
            for child in node.children:
                if child.type == "function_definition":
                    func_node = child
                    break
        if func_node is not None:
            skeleton_parts.append(_get_header_text(func_node, source_lines))

        elif node.type == "class_definition":
            name_node = node.child_by_field_name("name")
            class_name = name_node.text.decode("utf-8") if name_node else "<unknown>"
            method_headers =[]#now we want to integrate the method headers in this
            body_node = node.child_by_field_name("body")
            if body_node is not None:
                for child in body_node.children:
                    if child.type == "function_definition":
                        method_headers.append("    " + _get_header_text(child, source_lines))
            skeleton_parts.append(f"class {class_name}:\n" + "\n".join(method_headers))
 
        else:
            # imports, module-level assignments, if __name__ blocks, etc.
            skeleton_parts.append(node.text.decode("utf-8"))
 
    return "\n\n".join(skeleton_parts)

def get_skeletonized_context(file_path, start, end):
    """
    Real entry point: given a file and a flagged line range, returns
    the full target text + a skeleton of the rest of the file.
    """
    tree, source_bytes = AST_parser(file_path)
    target = resolve_target(tree, start, end)
    skeleton = build_file_skeleton(tree, source_bytes, target["start_line"], target["end_line"])
    return {
        "target": target,
        "skeleton": skeleton,
    }

#print(get_skeletonized_context("sample.py",9,9))

#One hop reovler
# 

import os

_tree_cache = {}

def get_cached_tree(file_path):
    if file_path not in _tree_cache:
        tree, source_bytes = AST_parser(file_path)
        _tree_cache[file_path] = tree
    return _tree_cache[file_path]

def collect_module_imports(tree):
    """
    Walks module-level import_from_statement nodes and returns a dict:
        imported_name -> module_name
    e.g. `from utils import sanitize` -> {"sanitize": "utils"}
    Only top-level imports are considered (matches your one-hop scope).
    """
    imports = {}

    for node in tree.root_node.children:
        if node.type != "import_from_statement":#deliberaly avpoiding that type to focus on from imports
            continue
        module_node= node.child_by_field_name("module_name")#this extracts eg: utiles - from utils import....
        if module_node is None:
            continue
        module_name = module_node.text.decode("utf-8")#this extracts the module name
        for child in node.children:#this extracts the children as in eg: from utils import a,b,c
            if child.type =="dotted_name" and child!=module_node:#dotted name is the imported name and child!=module_node is to ignore the module name
                name = child.text.decode("utf-8")
                imports[name] = module_name
            elif child.type == "aliased_import":#aliased import is the imported name like imports with 'as'
                name_node = child.child_by_field_name("name")#this extracts the imported name
                alias_node = child.child_by_field_name("alias")#this extracts the alias
                if name_node is not None and alias_node is not None:#we ensure that both name and alias are present
                    imports[alias_node.text.decode("utf-8")] = name_node.text.decode("utf-8")

    return imports

def collect_identifiers_used(func_node):
    """Returns the set of all identifier names referenced inside a node.
    Her func_node is a dictionary - best = {
                    "name": name_node.text.decode("utf-8") if name_node else "<unknown>",
                    "text": func_node.text.decode("utf-8"),
                    "start_line": start_row + 1,
                    "end_line": end_row + 1,
                    "span": span,   # <-- store it so the next comparison has something to check
                    }"""
    
    source_code = func_node.get("text")
    source_bytes = source_code.encode("utf-8")
    snippet_tree = parser.parse(source_bytes)

    identifiers = set()#avoid duplicates

    def walk(node):
        if node.type == "identifier":
            identifiers.add(node.text.decode("utf-8"))
        for child in node.children:
            walk(child)
    
    walk(snippet_tree.root_node)
    return identifiers


def resolve_local_path(base_dir, module_name):
    """Resolves a dotted module name to a local .py file path, relative to
    base_dir. Returns None if no matching local file exists -- treated
    as stdlib/third-party, correctly skipped without a hardcoded list."""

    rel_path = module_name.replace(".", os.path.sep) + ".py"
    candidate = os.path.join(base_dir, rel_path)
    if os.path.exists(candidate):
        return candidate
    return None

def extract_header(tree, source_bytes, symbol_name):
    """Finds a top-level function_definition or class_definition matching
    symbol_name and returns just its header (no body).
    Returns None if not found (e.g. symbol isn't a function/class, or
    doesn't exist -- both treated the same: nothing to add, skip quietly
    Uses the _get_header_text helper."""


    for node in tree.root_node.children:
        target = None
        if node.type == "function_definition":
            target = node
        elif node.type == "decorated_definition":
            for child in node.children:
                if child.type == "function_definition":
                    target = child
                    break
        elif node.type == "class_definition":
            target = node

        if target is None:
            continue

        name_node = target.child_by_field_name("name")
        if name_node is None or name_node.text.decode("utf-8") != symbol_name:#searching for the function name
            continue

        if target.type == "class_definition":
            return f"class {symbol_name}:"
        
        source_lines = source_bytes.decode("utf-8").splitlines()
        return _get_header_text(target, source_lines)

    return None
    
def resolve_one_hop_imports(current_file_path, target_func_node):
    """
    Real entry point. Given the file being analyzed and the flagged
    function's AST node, returns a dict:
        imported_name -> header_text
    for every local import actually used inside the target function.
    Third-party/stdlib imports and unresolvable symbols are silently
    excluded (not errors -- expected outcomes).
    """
    tree = get_cached_tree(current_file_path)
    all_imports = collect_module_imports(tree)
    used_identifiers = collect_identifiers_used(target_func_node)
    resolved_imports = {}
    #now we want to resolve the imports
    resolved_imports = {
        name: module for name,module in all_imports.items() if name in used_identifiers
    }
    base_dir = os.path.dirname(os.path.abspath(current_file_path))#this extracts the directory of the current file

    resolved ={}

    for name, module in resolved_imports.items():
        local_path = resolve_local_path(base_dir, module)
        if local_path is None:
            continue

        imported_tree, imported_source_bytes = AST_parser(local_path)
        header = extract_header(imported_tree, imported_source_bytes, name)
        if header is not None:
            resolved[name] = header
    return resolved

"""
Single entry point: given a file, runs Opengrep, writes sanity_check.json,
parses it, then runs AST skeletonization + one-hop import resolution for
every finding, printing everything.

NOTE: relies on the functions defined in your consolidated file
(AST_parser, resolve_target, build_file_skeleton, resolve_one_hop_imports,
parse_findings, status_generator) -- import or paste this into that file.
"""

import subprocess
import os


def run_full_pipeline(target_file, rules_path):
    json_output_path = "sanity_check.json"

    subprocess.run(
        [
            "opengrep",
            "--config", rules_path,
            "--json",
            "-o", json_output_path,
            target_file,
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    status = status_generator(json_output_path)
    print(f"STATUS: {status}")

    if status in ("FAILED",):
        print("Scan did not complete successfully -- stopping before AST/one-hop layers.")
        return

    findings = parse_findings(json_output_path)
    if not findings:
        print("No findings -- nothing further to process.")
        return

    tree, source_bytes = AST_parser(target_file)

    for f in findings:
        print("=" * 70)
        print(f"{f.path}:{f.start}  [{f.check_id}]")
        print(f"  severity: {f.extra_severity}  |  message: {f.extra_message}")

        target = resolve_target(tree, f.start, f.end)
        print(f"\n  -- TARGET ({target['kind']}) --")
        print("  " + target["text"].replace("\n", "\n  "))

        skeleton = build_file_skeleton(tree, source_bytes, target["start_line"], target["end_line"])
        print("\n  -- FILE SKELETON --")
        print("  " + skeleton.replace("\n", "\n  "))

        if target["kind"] == "function":
            func_node = find_enclosing_function(tree, f.start, f.end)
            imports = resolve_one_hop_imports(target_file, func_node)
            print("\n  -- ONE-HOP IMPORTS --")
            if imports:
                for name, header in imports.items():
                    print(f"    {name}: {header}")
            else:
                print("    (none resolved)")
        else:
            print("\n  -- ONE-HOP IMPORTS -- skipped (linear case)")


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python single_file_orchestrator.py <target_file.py> <rules_path>")
        sys.exit(1)
    run_full_pipeline(sys.argv[1], sys.argv[2])

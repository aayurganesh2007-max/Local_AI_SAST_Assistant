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
            start_row, end_row = node.start_point[0], node.end_point[0]#this extracts the start and end line of the function
            if start_row <= target_start <= end_row and start_row <= target_end <= end_row:
                span = end_row - start_row#span is the number of lines in the function
                if best is None or span < best[0]:#if the current function is smaller than the previous best, we update the best
                    name_node = func_node.child_by_field_name("name")
                    best = {
                        "name": name_node.text.decode("utf-8") if name_node else "<unknown>",
                        "text": func_node.text.decode("utf-8"),
                        "start_line": start_row + 1,  # Convert back to 1-based index
                        "end_line": end_row + 1,      # Convert back to 1-based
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
    exclude_start = exclude_start - 1
    exclude_end = exclude_end- - 1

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

print(get_skeletonized_context("sample.py",9,9))

        



    
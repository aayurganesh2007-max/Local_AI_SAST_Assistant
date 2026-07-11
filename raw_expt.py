import json

def status_generator(json_file) -> str:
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
    with open(json_file, 'r') as f:
        data = json.load(f)
    results = data.get("results", [])
    errors = data.get("errors", [])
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


def parse_findings(json_file):
    """
    Parses the findings from a JSON file and populates a class object with relavant fields. The fields are of two types one is statcis and aids with code structure, 
    results is of this form(but can vary a little- ,"results":[{"check_id":"semgrep-rules.python.lang.security.deserialization.avoid-pickle","path":"pickle.py","start":{"line":6,"col":12,"offset":82},"end":{"line":6,"col":30,"offset":100},"extra":{"metavars":{"$FUNC":{"start":{"line":6,"col":19,"offset":89},"end":{"line":6,"col":24,"offset":94},"abstract_content":"loads"}},"message":"Avoid using `pickle`, which is known to lead to code execution vulnerabilities. When unpickling, the serialized data could be manipulated to run arbitrary code. Instead, consider serializing the relevant data as JSON or a similar text-based serialization format.","metadata":{"owasp":["A08:2017 - Insecure Deserialization","A08:2021 - Software and Data Integrity Failures","A08:2025 - Software or Data Integrity Failures"],"cwe":["CWE-502: Deserialization of Untrusted Data"],"references":["https://docs.python.org/3/library/pickle.html"],"category":"security","technology":["python"],"cwe2022-top25":true,"cwe2021-top25":true,"subcategory":["audit"],"likelihood":"LOW","impact":"MEDIUM","confidence":"LOW"},"severity":"WARNING","fingerprint":"364dc625cbd1e41dfc40cd8a000a5c4b7c35e419844ce2fdd3e654319caa17841d1ecb66420709162678db05d5746569a94d2d73d4518c281db672520ca1b317_0","lines":"    return pickle.loads(data)","is_ignored":false,"validation_state":"NO_VALIDATOR","engine_kind":"OSS"}}],")
    from these the compulsory fields are check_id,path,start,end,extra.message,extra.severity
    dynamic fields are extra,metavars,extra.metadata,extra.fix
    Compulsory fields more or less is alwys present but cann be empty as well
    dynamic fields may or may not even be present, and can be empty as well, so need to handle that properly.

    args:
        json_file (str): The path to the JSON file containing the findings.in this its of this form {"check_id":"semgrep-rules.python.lang.security.audit.subprocess-shell-true",
"path":"sub.py",
"start":{"line":5,"col":58,"offset":99},
"end":{"line":5,"col":62,"offset":103},
"extra":{"metavars":{"$FUNC":{"start":{"line":5,"col":16,"offset":57},"end":{"line":5,"col":20,"offset":61},"abstract_content":"call"},"$TRUE":{"start":{"line":5,"col":58,"offset":99},"end":{"line":5,"col":62,"offset":103},"abstract_content":"True"}},
"message":"Found 'subprocess' function 'call' with 'shell=True'. This is dangerous because this call will spawn the command using a shell process. Doing so propagates current shell settings and variables, which makes it much easier for a malicious actor to execute commands. Use 'shell=False' instead.","fix":"False",
"metadata":{"source-rule-url":"https://bandit.readthedocs.io/en/latest/plugins/b602_subprocess_popen_with_shell_equals_true.html","owasp":["A01:2017 - Injection","A03:2021 - Injection","A05:2025 - Injection"],"cwe":["CWE-78: Improper Neutralization of Special Elements used in an OS Command ('OS Command Injection')"],
"references":["https://stackoverflow.com/questions/3172470/actual-meaning-of-shell-true-in-subprocess","https://docs.python.org/3/library/subprocess.html"],"category":"security",
"technology":["python"],
"cwe2022-top25":true,"cwe2021-top25":true,"subcategory":["secure default"],"likelihood":"HIGH","impact":"LOW","confidence":"MEDIUM"},

"severity":"ERROR",
"fingerprint":"5f63f0d0569ef84676d27e2e15799b9480716f92881a629a094744fe6e733b8cb8605fd9e052075d755814278ca03a525e437356a49dece62c103d42de715fb6_0","lines":"    subprocess.call(\"tar -cvf backup.tar \" + path, shell=True)","is_ignored":false,"validation_state":"NO_VALIDATOR","engine_kind":"OSS
 of this results seem to be the main concern to us
    returns:
    the class object populated with the findings
    """
    with open(json_file, 'r') as f:
        data = json.load(f) 
    
    results = data.get("results")#its guaranteed to be non empty
    """ we need the class to obey this results is of this form(but can vary a little- ,"results":[{"check_id":"semgrep-rules.python.lang.security.deserialization.avoid-pickle","path":"pickle.py","start":{"line":6,"col":12,"offset":82},"end":{"line":6,"col":30,"offset":100},"extra":{"metavars":{"$FUNC":{"start":{"line":6,"col":19,"offset":89},"end":{"line":6,"col":24,"offset":94},"abstract_content":"loads"}},"message":"Avoid using `pickle`, which is known to lead to code execution vulnerabilities. When unpickling, the serialized data could be manipulated to run arbitrary code. Instead, consider serializing the relevant data as JSON or a similar text-based serialization format.","metadata":{"owasp":["A08:2017 - Insecure Deserialization","A08:2021 - Software and Data Integrity Failures","A08:2025 - Software or Data Integrity Failures"],"cwe":["CWE-502: Deserialization of Untrusted Data"],"references":["https://docs.python.org/3/library/pickle.html"],"category":"security","technology":["python"],"cwe2022-top25":true,"cwe2021-top25":true,"subcategory":["audit"],"likelihood":"LOW","impact":"MEDIUM","confidence":"LOW"},"severity":"WARNING","fingerprint":"364dc625cbd1e41dfc40cd8a000a5c4b7c35e419844ce2fdd3e654319caa17841d1ecb66420709162678db05d5746569a94d2d73d4518c281db672520ca1b317_0","lines":"    return pickle.loads(data)","is_ignored":false,"validation_state":"NO_VALIDATOR","engine_kind":"OSS"}}],")
from these the compulsory fields are check_id,path,start,end,extra.message,extra.severity
dynamic fields are extra.metavars,extra.metadata,extra.fix
Compulsory fields more or less is alwys present but cann be empty as well
dynamic fiedls may or may not evenn be present, and can be empty as well, so need to handle that properly"""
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
        
    #while looping make sure not to forget the static fields can be empyt and if empty needs to be reported appropriately, and dynamiv fields may or may not exist, and if exist can be empyt, but empty or absent neednt be reported here
    
    findings = []
    for r in results:
        check_id = r.get("check_id")
        path = r.get("path")
        start = r.get("start")
        end = r.get("end")
        extra = r.get("extra", {}) or {}
        extra_message = extra.get("message")
        extra_severity = extra.get("severity")
        extra_metavars = extra.get("metavars")
        extra_metadata = extra.get("metadata")
        extra_fix = extra.get("fix")

        finding = Finding(check_id, path, start, end, extra_message, extra_severity, extra_metavars, extra_metadata, extra_fix)
        findings.append(finding)

    return findings
        
    
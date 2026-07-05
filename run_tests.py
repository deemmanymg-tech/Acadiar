import importlib.util, sys, os, tempfile, unittest, inspect, pathlib
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
TESTS = os.path.join(ROOT, "tests")
passed=failed=errored=collect=0
fails=[]
for fn in sorted(os.listdir(TESTS)):
    if not (fn.startswith("test_") and fn.endswith(".py")): continue
    path=os.path.join(TESTS, fn); modname="t_"+fn[:-3]
    try:
        spec=importlib.util.spec_from_file_location(modname, path)
        mod=importlib.util.module_from_spec(spec); sys.modules[modname]=mod
        spec.loader.exec_module(mod)
    except Exception as e:
        collect+=1; fails.append((fn,"COLLECT",repr(e)[:200])); continue
    for name,obj in list(vars(mod).items()):
        if name.startswith("test_") and callable(obj) and not inspect.isclass(obj):
            sig=inspect.signature(obj); kw={}
            if "tmp_path" in sig.parameters: kw["tmp_path"]=pathlib.Path(tempfile.mkdtemp())
            try: obj(**kw); passed+=1
            except AssertionError as e: failed+=1; fails.append((fn+"::"+name,"FAIL",(str(e) or "AssertionError")[:200]))
            except Exception as e: errored+=1; fails.append((fn+"::"+name,"ERROR",repr(e)[:200]))
        elif inspect.isclass(obj) and issubclass(obj, unittest.TestCase) and obj is not unittest.TestCase:
            suite=unittest.TestLoader().loadTestsFromTestCase(obj); r=unittest.TestResult(); suite.run(r)
            n=suite.countTestCases(); nf=len(r.failures); ne=len(r.errors)
            passed+=n-nf-ne; failed+=nf; errored+=ne
            for t,tb in r.failures: fails.append((str(t),"FAIL",tb.strip().splitlines()[-1][:200]))
            for t,tb in r.errors: fails.append((str(t),"ERROR",tb.strip().splitlines()[-1][:200]))
print("===RESULT=== PASSED",passed,"FAILED",failed,"ERRORED",errored,"COLLECT_ERRORS",collect)
for f in fails: print(" -",f[0],"|",f[1],"|",f[2])

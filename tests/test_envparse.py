from envdoctor.envparse import parse_env_file, compare_env, looks_like_secret, is_placeholder
import tempfile, os
def _f(content):
    fd, path = tempfile.mkstemp(); os.write(fd, content.encode()); os.close(fd); return path
def test_parse_basic():
    e,err = parse_env_file(_f("A=1\nB=two\n# comment\n\nC='quoted'\n"))
    assert e=={"A":"1","B":"two","C":"quoted"} and err==[]
def test_parse_export_prefix():
    e,_ = parse_env_file(_f("export TOKEN=abc\n")); assert e["TOKEN"]=="abc"
def test_parse_invalid_line():
    _,err = parse_env_file(_f("NOEQUALS\n")); assert len(err)==1
def test_parse_invalid_name():
    _,err = parse_env_file(_f("1BAD=x\n")); assert len(err)==1
def test_compare_missing_and_extra():
    d=compare_env({"A":"1","X":"9"},{"A":"1","B":"2"})
    assert d["missing"]==["B"] and d["extra"]==["X"]
def test_compare_empty():
    assert compare_env({"A":""},{"A":"x"})["empty"]==["A"]
def test_placeholder_detection():
    assert is_placeholder("changeme") and is_placeholder("your-key-here") and not is_placeholder("real-value-123")
def test_secret_github_token_redacted_label():
    assert looks_like_secret("TOKEN","ghp_"+"a"*36) is not None
def test_secret_aws_key():
    assert looks_like_secret("KEY","AKIA"+"1"*16) is not None
def test_secret_normal_value_not_flagged():
    assert looks_like_secret("DEBUG","true") is None
def test_secret_high_entropy_sensitive_name():
    assert looks_like_secret("API_KEY","kX9$mQ2!vR7#zP4&wL8@nT3$hJ6%") is not None

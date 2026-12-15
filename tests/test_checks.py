from envdoctor.checks import check_ports, check_env_files, check_project, check_system, check_disk, check_git
from envdoctor.models import Status
import socket
def test_port_invalid():
    r=check_ports([0,70000,"x"]); assert all(x.status==Status.FAIL for x in r)
def test_port_free():
    s=socket.socket(); s.bind(("127.0.0.1",0)); port=s.getsockname()[1]; s.close()
    assert check_ports([port])[0].status==Status.PASS
def test_port_in_use():
    s=socket.socket(); s.bind(("127.0.0.1",0)); port=s.getsockname()[1]
    try: assert check_ports([port])[0].status==Status.WARN
    finally: s.close()
def test_system_checks_pass():
    assert any(r.status==Status.PASS for r in check_system())
def test_disk_check():
    assert len(check_disk("."))==1
def test_env_missing_var(tmp_path):
    (tmp_path/".env.example").write_text("NEED_ME=\n")
    (tmp_path/".env").write_text("OTHER=1\n")
    ids=[r.check_id for r in check_env_files(str(tmp_path))]
    assert any("NEED_ME" in i for i in ids)
def test_env_no_files_skips(tmp_path):
    r=check_env_files(str(tmp_path)); assert r[0].status==Status.SKIP
def test_env_secret_never_in_detail(tmp_path):
    secret="ghp_"+"z"*36
    (tmp_path/".env").write_text(f"TOKEN={secret}\n")
    for r in check_env_files(str(tmp_path)): assert secret not in r.detail and secret not in r.fix
def test_project_missing_files(tmp_path):
    titles=[r.title for r in check_project(str(tmp_path))]
    assert any("README" in t for t in titles)
def test_git_not_repo(tmp_path):
    assert check_git(str(tmp_path))[0].status==Status.WARN

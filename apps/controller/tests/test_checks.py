from devlab.engine.checks import parse_check_output
from devlab.engine.runtime import parse_ssh_config


def test_parses_last_json_line_and_ignores_noise():
    out = 'starting\n{"not": "a result"}\n{"passed": false, "checks": [{"name": "A", "passed": false, "hint": "h"}]}\n'
    result = parse_check_output(out)
    assert result.error == ""
    assert result.passed is False
    assert result.checks[0].name == "A" and result.checks[0].hint == "h"


def test_passed_flag_is_recomputed_from_checks():
    out = '{"passed": true, "checks": [{"name": "A", "passed": true}, {"name": "B", "passed": false}]}'
    assert parse_check_output(out).passed is False


def test_empty_check_list_never_passes():
    assert parse_check_output('{"passed": true, "checks": []}').passed is False


def test_missing_json_is_an_error():
    result = parse_check_output("bash: jq: command not found\n")
    assert result.passed is False and "did not print" in result.error


def test_malformed_entry_is_an_error():
    result = parse_check_output('{"passed": true, "checks": ["oops"]}')
    assert result.passed is False and "malformed" in result.error


def test_parse_ssh_config_handles_quoted_windows_paths():
    text = """Host default
  HostName 127.0.0.1
  User vagrant
  Port 2222
  UserKnownHostsFile /dev/null
  IdentityFile "C:/Users/me/lab/.vagrant/machines/default/virtualbox/private_key"
  IdentitiesOnly yes
"""
    info = parse_ssh_config(text)
    assert (info.host, info.port, info.user) == ("127.0.0.1", 2222, "vagrant")
    assert info.key_file == "C:/Users/me/lab/.vagrant/machines/default/virtualbox/private_key"


def test_trailing_error_cannot_reuse_an_earlier_pass():
    earlier = '{"checks":[{"name":"first","passed":true}]}\n'
    for last in ("interrupted", '{"checks":', '{"error":"timeout"}'):
        result = parse_check_output(earlier + last + "\n")
        assert result.error and not result.passed

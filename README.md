# release-py
Python tool and library to help build your release process from a declarative config

## Checking required commands

Run `release validate` or `release -f path/to/release.yaml validate` to check
the configuration and see which tools from `run.command` steps are available
on your current PATH. Validation does not execute steps. Missing tools are
advisory and do not change the exit status.

The check recognizes simple commands, pipelines and command lists. It does
not evaluate shell expressions, inspect scripts or account for aliases,
shell built-ins or changes to PATH at release time.

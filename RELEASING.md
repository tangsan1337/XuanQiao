# Releasing XuanQiao

Releases are published to [PyPI](https://pypi.org/project/xuanqiao/) by
[`.github/workflows/publish.yml`](.github/workflows/publish.yml) using
[PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/) (OIDC). No PyPI API
token or repository secret is stored in GitHub.

## One-time setup

1. In the GitHub repository, create an environment named `pypi` under
   **Settings → Environments**.
2. On PyPI, open **Publishing → Add a pending publisher** for project `xuanqiao` and
   configure:
   - Owner: `tangsan1337`
   - Repository: `XuanQiao`
   - Workflow: `publish.yml`
   - Environment: `pypi`
3. Optionally enable required reviewers on the `pypi` environment so every upload needs
   an approval.

## Release checklist

1. Update `__version__` in [`xuanqiao/_about.py`](xuanqiao/_about.py) (for example from
   `1.0.0.dev0` to `1.0.0`) and commit the change.
2. Verify the build locally:

   ```bash
   python -m pip install -U pip build twine
   python -m build
   python -m twine check dist/*
   ```

3. Create and push the release tag:

   ```bash
   git tag v1.0.0
   git push origin master --tags
   ```

4. Create a GitHub Release for that tag. Publishing the release starts the
   **Publish to PyPI** workflow, which builds the wheel and sdist, checks their metadata
   with `twine check`, and uploads them through Trusted Publishing.
5. Verify the new version at <https://pypi.org/project/xuanqiao/>.

If an upload needs to be retried, open **Actions → Publish to PyPI → Run workflow** and
enter the existing tag. The version in `xuanqiao/_about.py` must be unique on PyPI: an
already published version cannot be uploaded again.

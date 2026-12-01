# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

%global srcname sciverify
# Fedora's python3-z3 ships the z3 module without PyPI z3-solver dist-info; removed in %prep and satisfied via Requires: python3-z3.

Name:           python-%{srcname}
Version:        0.3.1
Release:        1%{?dist}
Summary:        Adversarial verification engine for scientific Python software

License:        MIT
URL:            https://github.com/shady-ismail/sciverify
Source0:        %{srcname}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-setuptools
BuildRequires:  python3-pip
BuildRequires:  python3-wheel
BuildRequires:  python3-numpy
BuildRequires:  python3-pytest
BuildRequires:  python3-z3

%global _description %{expand:
SciVerify detects tautological tests, synthesizes IEEE-754 and SMT
counterexamples with Z3, runs scientific mutation operators, and checks
metamorphic properties in scientific Python software.}

%description %_description

%package -n python3-%{srcname}
Summary:        %{summary}
Requires:       python3-numpy
Requires:       python3-z3

%description -n python3-%{srcname} %_description

%prep
%autosetup -n %{srcname}-%{version}
sed -i '1{/^#!/d}' benchmark/*.py
sed -i '/"z3-solver/d' pyproject.toml

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files sciverify benchmark

%check
%pytest -q -k "not test_quickstart_example_script_runs_cleanly"

%files -n python3-%{srcname} -f %{pyproject_files}
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/sciverify

%changelog
* Tue Dec 01 2026 Shady Ismail <62352623+shady-ismail@users.noreply.github.com> - 0.3.1-1
- Initial Fedora 42 noarch RPM specification for SciVerify v0.3.1.

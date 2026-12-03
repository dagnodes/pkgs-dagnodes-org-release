# dagnodes-org-release -- the bootstrap package for the DagNodes DNF repository.
#
# Payload is two config files, no code: the [dagnodes-org] .repo definition and the org public
# signing key it trusts. Installing it makes `dnf install <package>` from pkgs.dagnodes.org
# resolve and verify against a locally trusted key, so a new host needs no manual .repo or
# `rpm --import` step. The package is noarch and built once per served tree (.el9, .el10, .fc44):
# the dist tag routes each build into its tree (dagnodes/pkgs publish.yml keys on the .elN/.fcN
# filename), and the .repo it ships names that family's tree -- dagnodes-org.repo for EL,
# dagnodes-org-fedora.repo for Fedora, selected at build time by the distribution's own %fedora macro,
# since dnf has no variable for the family a host belongs to. Within a family the payload is
# identical across releases. The shipped key is NOT committed -- CI exports it from the signing
# secret at build time, so the copy in the package can never drift from the key that signs the
# packages it verifies.

Name:           dagnodes-org-release
# Single source of the version: packaging/VERSION (the Makefile reads the same file), so a
# release bump touches one place. A bare spec parse without --define "_sourcedir packaging"
# yields an empty Version; the Makefile and CI pass it.
Version:        %(cat %{_sourcedir}/VERSION)
# Plain "1" for a final vX.Y.Z release; CI's RPM_RELEASE overrides it to an rc prerelease
# ("0.rcN") or a dev snapshot. The leading "0." on a pre-release Release is the Fedora
# convention: rpm's version comparison then ranks a real release (Release "1") above any snapshot
# that preceded it.
Release:        %{!?rpm_release:1}%{?rpm_release}%{?dist}
Summary:        DagNodes DNF repository configuration and signing key

License:        AGPL-3.0-or-later
URL:            https://pkgs.dagnodes.org/
Source0:        dagnodes-org.repo
Source1:        RPM-GPG-KEY-dagnodes-org
Source2:        VERSION
Source3:        dagnodes-org-fedora.repo

BuildArch:      noarch

# Config files only: no ELF, so suppress the debuginfo subpackage and the binary build-root
# policy steps (ldconfig/strip) that do not apply to a code-free noarch package.
%global debug_package %{nil}
%global __brp_ldconfig %{nil}
%global __brp_strip %{nil}
%global __brp_strip_static_archive %{nil}
%global __brp_strip_comment_note %{nil}

%global _repofile   %{_sysconfdir}/yum.repos.d/dagnodes-org.repo
%global _gpgkeyfile %{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-dagnodes-org

%description
Configures the DagNodes DNF/YUM repository (https://pkgs.dagnodes.org/) and installs the
organization's public signing key at %{_gpgkeyfile}. With this package installed,
`dnf install <package>` from the DagNodes repository resolves without a hand-written .repo file
and verifies package and repository-metadata signatures (gpgcheck, repo_gpgcheck) against a
locally trusted key. The .repo names the host's family tree (el/ or fedora/) and serves every
release and arch of that family via $releasever and $basearch.

%prep
# No sources are unpacked: the two payload files are placed verbatim by the install section.

%install
# The family is a build-time fact: %%fedora is set by fedora-release on a Fedora build host and
# unset on EL, so the Fedora build ships the fedora/ .repo and every other build the el/ one.
%if 0%{?fedora}
install -Dpm 0644 %{SOURCE3} %{buildroot}%{_repofile}
%else
install -Dpm 0644 %{SOURCE0} %{buildroot}%{_repofile}
%endif
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_gpgkeyfile}

%files
# noreplace: a host that hand-edits the .repo (a mirror, a disabled state) keeps its version on
# upgrade; a changed shipped file lands as dagnodes-org.repo.rpmnew for the admin to reconcile.
%config(noreplace) %{_repofile}
%{_gpgkeyfile}

%changelog
* Thu Dec 03 2026 DagNodes Package Signing <tools@dagnodes.org> - 1.0.0-1
- Initial release: the [dagnodes-org] repository definition for EL and Fedora hosts and the
  DagNodes signing key, so a new host installs the repository and its trust root in one
  `dnf install` of dagnodes-org-release from https://pkgs.dagnodes.org/.

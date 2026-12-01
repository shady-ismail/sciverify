# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

class Sciverify < Formula
  include Language::Python::Virtualenv

  desc "Adversarial verification engine for scientific Python software"
  homepage "https://github.com/shady-ismail/sciverify"
  url "https://github.com/shady-ismail/sciverify/archive/refs/tags/v0.3.1.tar.gz"
  sha256 "eb95809fc9ac8c93cf12a4187e537bd56474e5961951c9869933f12ce35d4c77"
  license "MIT"

  depends_on "python@3.12"

  def install
    venv = virtualenv_create(libexec, "python3.12")
    venv.pip_install_and_link buildpath
  end

  test do
    output = shell_output("#{bin}/sciverify --help")
    assert_match "prove-fp64", output
  end
end

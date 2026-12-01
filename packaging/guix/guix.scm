;; SPDX-FileCopyrightText: 2026 Shady Ismail
 ;;
 ;; SPDX-License-Identifier: MIT
 ;;
 ;; Experimental GNU Guix package definition for SciVerify.
 ;; Syntax-validated in CI; not yet built inside a GNU Guix daemon on GitHub Actions.

(use-modules (guix packages)
             (guix download)
             (guix build-system pyproject)
             (guix build-system python)
             ((guix licenses) #:prefix license:)
             (gnu packages check)
             (gnu packages maths)
             (gnu packages python-build)
             (gnu packages python-xyz))

(define-public python-sciverify
  (package
    (name "python-sciverify")
    (version "0.3.1")
    (source
      (origin
        (method url-fetch)
        (uri (string-append
               "https://github.com/shady-ismail/sciverify/archive/refs/tags/v"
               version ".tar.gz"))
        (sha256
          (base32 "0xscbpijrw9kk63cjl8rjvjp8r6mgd9pw6542b7r735cr6gq15gb"))))
    (build-system pyproject-build-system)
    (native-inputs (list python-setuptools python-wheel python-pytest))
    (propagated-inputs (list python-numpy python-z3))
    (home-page "https://github.com/shady-ismail/sciverify")
    (synopsis "Adversarial verification engine for scientific Python software")
    (description
      "SciVerify detects tautological tests, synthesizes IEEE-754 and SMT
counterexamples with Z3, runs scientific mutation operators, and checks
metamorphic invariants in scientific Python code.")
    (license license:expat)))

python-sciverify

/*  thermomagic.pl -- thermodynamic compression, pure mathematics and magic circuits.

    Load:   swipl thermomagic/thermomagic.pl
    Try:    ?- print_trace(c(2,[t(0),cnot(0,1),h(1),h(1),cnot(0,1),t(0)])).
            ?- simplify_proved(c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]), Rules, F), tcount(F, T).
            ?- experiment(H).
    Tests:  swipl -q -g run_tests -t halt thermomagic/tests/io_pairs.pl
            swipl -q -g run_pq_tests -t halt thermomagic/tests/pq_pairs.pl
    Signed proofs:
            ?- public_root(myseed, Root), sign_proof(myseed, 0, c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]), Cert),
               verify_certificate(Root, Cert).
*/

:- ensure_loaded(ring).
:- ensure_loaded(circuit).
:- ensure_loaded(rewrite).
:- ensure_loaded(retrieval).
:- ensure_loaded(experiment).
:- ensure_loaded(proofs).
:- ensure_loaded(pqsign).

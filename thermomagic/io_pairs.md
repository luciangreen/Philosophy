# thermomagic: 200 input/output pairs

Each query binds `Out`; the expected value is what the Python reference model gives.
Run them against the Prolog code with `swipl -q -g run_tests -t halt thermomagic/tests/io_pairs.pl`.

| Category | Pairs |
|---|---|
| ring/add | 10 |
| ring/canon | 8 |
| ring/sqrt2 | 3 |
| ring/hadamard | 4 |
| circuit/unitary | 5 |
| circuit/equiv | 25 |
| magic/tcount | 10 |
| magic/energy | 10 |
| rewrite/simplify | 20 |
| rewrite/random | 30 |
| visual/render | 10 |
| visual/trace | 5 |
| compress/lz78 | 10 |
| compress/ncd | 12 |
| retrieve/rank | 8 |
| retrieve/exact | 6 |
| retrieve/normal_form | 3 |
| retrieve/surface | 4 |
| retrieve/compressed | 4 |
| experiment/retrieval | 2 |
| experiment/tcount | 2 |
| experiment/generator | 3 |
| proof/rules | 4 |
| proof/ring | 2 |

## 1. Exact sum of e(0,[1,0,0,0]) and e(0,[1,0,0,0])

Category: `ring/add`

```prolog
?- radd(e(0,[1,0,0,0]),e(0,[1,0,0,0]),Out).
Out = e(0,[2,0,0,0])
```

## 2. Exact sum of e(0,[1,0,0,0]) and e(0,[-1,0,0,0])

Category: `ring/add`

```prolog
?- radd(e(0,[1,0,0,0]),e(0,[-1,0,0,0]),Out).
Out = e(0,[0,0,0,0])
```

## 3. Exact sum of e(0,[0,1,0,0]) and e(0,[0,0,0,1])

Category: `ring/add`

```prolog
?- radd(e(0,[0,1,0,0]),e(0,[0,0,0,1]),Out).
Out = e(0,[0,1,0,1])
```

## 4. Exact sum of e(0,[0,1,0,0]) and e(0,[0,0,0,-1])

Category: `ring/add`

```prolog
?- radd(e(0,[0,1,0,0]),e(0,[0,0,0,-1]),Out).
Out = e(0,[0,1,0,-1])
```

## 5. Exact sum of e(1,[1,0,0,0]) and e(1,[1,0,0,0])

Category: `ring/add`

```prolog
?- radd(e(1,[1,0,0,0]),e(1,[1,0,0,0]),Out).
Out = e(0,[0,1,0,-1])
```

## 6. Exact sum of e(1,[1,0,0,0]) and e(0,[1,0,0,0])

Category: `ring/add`

```prolog
?- radd(e(1,[1,0,0,0]),e(0,[1,0,0,0]),Out).
Out = e(1,[1,1,0,-1])
```

## 7. Exact sum of e(2,[1,0,0,0]) and e(2,[1,0,0,0])

Category: `ring/add`

```prolog
?- radd(e(2,[1,0,0,0]),e(2,[1,0,0,0]),Out).
Out = e(0,[1,0,0,0])
```

## 8. Exact sum of e(1,[0,1,0,0]) and e(1,[0,0,0,-1])

Category: `ring/add`

```prolog
?- radd(e(1,[0,1,0,0]),e(1,[0,0,0,-1]),Out).
Out = e(0,[1,0,0,0])
```

## 9. Exact sum of e(0,[2,3,-1,4]) and e(0,[-2,1,1,0])

Category: `ring/add`

```prolog
?- radd(e(0,[2,3,-1,4]),e(0,[-2,1,1,0]),Out).
Out = e(0,[0,4,0,4])
```

## 10. Exact sum of e(3,[1,1,1,1]) and e(1,[0,1,0,0])

Category: `ring/add`

```prolog
?- radd(e(3,[1,1,1,1]),e(1,[0,1,0,0]),Out).
Out = e(2,[1,1,2,0])
```

## 11. Canonical form of e(0,[1,0,0,0])

Category: `ring/canon`

```prolog
?- canon(e(0,[1,0,0,0]),Out).
Out = e(0,[1,0,0,0])
```

## 12. Canonical form of e(0,[0,1,0,-1])

Category: `ring/canon`

```prolog
?- canon(e(0,[0,1,0,-1]),Out).
Out = e(0,[0,1,0,-1])
```

## 13. Canonical form of e(2,[2,0,0,0])

Category: `ring/canon`

```prolog
?- canon(e(2,[2,0,0,0]),Out).
Out = e(0,[1,0,0,0])
```

## 14. Canonical form of e(1,[0,1,0,-1])

Category: `ring/canon`

```prolog
?- canon(e(1,[0,1,0,-1]),Out).
Out = e(0,[1,0,0,0])
```

## 15. Canonical form of e(3,[2,0,0,0])

Category: `ring/canon`

```prolog
?- canon(e(3,[2,0,0,0]),Out).
Out = e(1,[1,0,0,0])
```

## 16. Canonical form of e(2,[0,2,0,-2])

Category: `ring/canon`

```prolog
?- canon(e(2,[0,2,0,-2]),Out).
Out = e(0,[0,1,0,-1])
```

## 17. Canonical form of e(0,[0,0,0,0])

Category: `ring/canon`

```prolog
?- canon(e(0,[0,0,0,0]),Out).
Out = e(0,[0,0,0,0])
```

## 18. Canonical form of e(4,[4,0,0,0])

Category: `ring/canon`

```prolog
?- canon(e(4,[4,0,0,0]),Out).
Out = e(0,[1,0,0,0])
```

## 19. Numerator [1,0,0,0] times sqrt 2

Category: `ring/sqrt2`

```prolog
?- times_sqrt2([1,0,0,0],Out).
Out = [0,1,0,-1]
```

## 20. Numerator [0,1,0,0] times sqrt 2

Category: `ring/sqrt2`

```prolog
?- times_sqrt2([0,1,0,0],Out).
Out = [1,0,1,0]
```

## 21. Numerator [1,2,3,4] times sqrt 2

Category: `ring/sqrt2`

```prolog
?- times_sqrt2([1,2,3,4],Out).
Out = [-2,4,6,2]
```

## 22. Hadamard on amplitudes e(0,[1,0,0,0]) and e(0,[0,0,0,0])

Category: `ring/hadamard`

```prolog
?- h_pair(e(0,[1,0,0,0]),e(0,[0,0,0,0]),B0,B1), Out = [B0,B1].
Out = [e(1,[1,0,0,0]),e(1,[1,0,0,0])]
```

## 23. Hadamard on amplitudes e(0,[1,0,0,0]) and e(0,[1,0,0,0])

Category: `ring/hadamard`

```prolog
?- h_pair(e(0,[1,0,0,0]),e(0,[1,0,0,0]),B0,B1), Out = [B0,B1].
Out = [e(0,[0,1,0,-1]),e(0,[0,0,0,0])]
```

## 24. Hadamard on amplitudes e(1,[1,0,0,0]) and e(1,[1,0,0,0])

Category: `ring/hadamard`

```prolog
?- h_pair(e(1,[1,0,0,0]),e(1,[1,0,0,0]),B0,B1), Out = [B0,B1].
Out = [e(0,[1,0,0,0]),e(0,[0,0,0,0])]
```

## 25. Hadamard on amplitudes e(0,[0,1,0,0]) and e(0,[1,0,0,0])

Category: `ring/hadamard`

```prolog
?- h_pair(e(0,[0,1,0,0]),e(0,[1,0,0,0]),B0,B1), Out = [B0,B1].
Out = [e(1,[1,1,0,0]),e(1,[-1,1,0,0])]
```

## 26. Exact matrix (columns) of c(1,[h(0)])

Category: `circuit/unitary`

```prolog
?- unitary(c(1,[h(0)]),Out).
Out = [[e(1,[1,0,0,0]),e(1,[1,0,0,0])],[e(1,[1,0,0,0]),e(1,[-1,0,0,0])]]
```

## 27. Exact matrix (columns) of c(1,[t(0)])

Category: `circuit/unitary`

```prolog
?- unitary(c(1,[t(0)]),Out).
Out = [[e(0,[1,0,0,0]),e(0,[0,0,0,0])],[e(0,[0,0,0,0]),e(0,[0,1,0,0])]]
```

## 28. Exact matrix (columns) of c(1,[x(0)])

Category: `circuit/unitary`

```prolog
?- unitary(c(1,[x(0)]),Out).
Out = [[e(0,[0,0,0,0]),e(0,[1,0,0,0])],[e(0,[1,0,0,0]),e(0,[0,0,0,0])]]
```

## 29. Exact matrix (columns) of c(2,[cnot(0,1)])

Category: `circuit/unitary`

```prolog
?- unitary(c(2,[cnot(0,1)]),Out).
Out = [[e(0,[1,0,0,0]),e(0,[0,0,0,0]),e(0,[0,0,0,0]),e(0,[0,0,0,0])],[e(0,[0,0,0,0]),e(0,[0,0,0,0]),e(0,[0,0,0,0]),e(0,[1,0,0,0])],[e(0,[0,0,0,0]),e(0,[0,0,0,0]),e(0,[1,0,0,0]),e(0,[0,0,0,0])],[e(0,[0,0,0,0]),e(0,[1,0,0,0]),e(0,[0,0,0,0]),e(0,[0,0,0,0])]]
```

## 30. Exact matrix (columns) of c(1,[h(0),t(0),h(0)])

Category: `circuit/unitary`

```prolog
?- unitary(c(1,[h(0),t(0),h(0)]),Out).
Out = [[e(2,[1,1,0,0]),e(2,[1,-1,0,0])],[e(2,[1,-1,0,0]),e(2,[1,1,0,0])]]
```

## 31. Are c(1,[h(0),h(0)]) and c(1,[]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[h(0),h(0)]),c(1,[])) -> Out = true ; Out = false ).
Out = true
```

## 32. Are c(1,[t(0),t(0)]) and c(1,[s(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[t(0),t(0)]),c(1,[s(0)])) -> Out = true ; Out = false ).
Out = true
```

## 33. Are c(1,[s(0),s(0)]) and c(1,[z(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[s(0),s(0)]),c(1,[z(0)])) -> Out = true ; Out = false ).
Out = true
```

## 34. Are c(1,[t(0)]) and c(1,[]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[t(0)]),c(1,[])) -> Out = true ; Out = false ).
Out = false
```

## 35. Are c(1,[h(0),z(0),h(0)]) and c(1,[x(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[h(0),z(0),h(0)]),c(1,[x(0)])) -> Out = true ; Out = false ).
Out = true
```

## 36. Are c(1,[h(0),x(0),h(0)]) and c(1,[z(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[h(0),x(0),h(0)]),c(1,[z(0)])) -> Out = true ; Out = false ).
Out = true
```

## 37. Are c(1,[t(0),tdg(0)]) and c(1,[]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[t(0),tdg(0)]),c(1,[])) -> Out = true ; Out = false ).
Out = true
```

## 38. Are c(1,[s(0),sdg(0)]) and c(1,[]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[s(0),sdg(0)]),c(1,[])) -> Out = true ; Out = false ).
Out = true
```

## 39. Are c(1,[x(0),z(0)]) and c(1,[z(0),x(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[x(0),z(0)]),c(1,[z(0),x(0)])) -> Out = true ; Out = false ).
Out = false
```

## 40. Are c(1,[x(0),t(0),x(0)]) and c(1,[tdg(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[x(0),t(0),x(0)]),c(1,[tdg(0)])) -> Out = true ; Out = false ).
Out = false
```

## 41. Are c(2,[cnot(0,1),cnot(0,1)]) and c(2,[]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[cnot(0,1),cnot(0,1)]),c(2,[])) -> Out = true ; Out = false ).
Out = true
```

## 42. Are c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]) and c(2,[cnot(1,0),cnot(0,1),cnot(1,0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),c(2,[cnot(1,0),cnot(0,1),cnot(1,0)])) -> Out = true ; Out = false ).
Out = true
```

## 43. Are c(2,[h(0),h(1),cnot(0,1),h(0),h(1)]) and c(2,[cnot(1,0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[h(0),h(1),cnot(0,1),h(0),h(1)]),c(2,[cnot(1,0)])) -> Out = true ; Out = false ).
Out = true
```

## 44. Are c(2,[t(0),cnot(0,1)]) and c(2,[cnot(0,1),t(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[t(0),cnot(0,1)]),c(2,[cnot(0,1),t(0)])) -> Out = true ; Out = false ).
Out = true
```

## 45. Are c(2,[t(1),cnot(0,1)]) and c(2,[cnot(0,1),t(1)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[t(1),cnot(0,1)]),c(2,[cnot(0,1),t(1)])) -> Out = true ; Out = false ).
Out = false
```

## 46. Are c(2,[x(0),cnot(0,1)]) and c(2,[cnot(0,1),x(0),x(1)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[x(0),cnot(0,1)]),c(2,[cnot(0,1),x(0),x(1)])) -> Out = true ; Out = false ).
Out = true
```

## 47. Are c(2,[z(1),cnot(0,1)]) and c(2,[cnot(0,1),z(0),z(1)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[z(1),cnot(0,1)]),c(2,[cnot(0,1),z(0),z(1)])) -> Out = true ; Out = false ).
Out = true
```

## 48. Are c(2,[h(0),cnot(0,1)]) and c(2,[cnot(0,1),h(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[h(0),cnot(0,1)]),c(2,[cnot(0,1),h(0)])) -> Out = true ; Out = false ).
Out = false
```

## 49. Are c(3,[cnot(0,1),cnot(1,2),cnot(0,1)]) and c(3,[cnot(1,2),cnot(0,2)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(3,[cnot(0,1),cnot(1,2),cnot(0,1)]),c(3,[cnot(1,2),cnot(0,2)])) -> Out = true ; Out = false ).
Out = true
```

## 50. Are c(3,[t(2),h(0),cnot(0,1)]) and c(3,[h(0),cnot(0,1),t(2)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(3,[t(2),h(0),cnot(0,1)]),c(3,[h(0),cnot(0,1),t(2)])) -> Out = true ; Out = false ).
Out = true
```

## 51. Are c(1,[rz(0,3),rz(0,5)]) and c(1,[]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[rz(0,3),rz(0,5)]),c(1,[])) -> Out = true ; Out = false ).
Out = true
```

## 52. Are c(1,[rz(0,9)]) and c(1,[t(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[rz(0,9)]),c(1,[t(0)])) -> Out = true ; Out = false ).
Out = true
```

## 53. Are c(1,[rz(0,-1)]) and c(1,[tdg(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(1,[rz(0,-1)]),c(1,[tdg(0)])) -> Out = true ; Out = false ).
Out = true
```

## 54. Are c(2,[t(0)]) and c(1,[t(0)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[t(0)]),c(1,[t(0)])) -> Out = true ; Out = false ).
Out = false
```

## 55. Are c(2,[cnot(1,0),t(0),cnot(1,0)]) and c(2,[cnot(0,1),t(0),cnot(0,1)]) exactly equal?

Category: `circuit/equiv`

```prolog
?- ( equiv(c(2,[cnot(1,0),t(0),cnot(1,0)]),c(2,[cnot(0,1),t(0),cnot(0,1)])) -> Out = true ; Out = false ).
Out = false
```

## 56. T-count (magic) of c(1,[t(0)])

Category: `magic/tcount`

```prolog
?- tcount(c(1,[t(0)]),Out).
Out = 1
```

## 57. Energy (gates + 3 x T-count) of c(1,[t(0)])

Category: `magic/energy`

```prolog
?- energy(c(1,[t(0)]),Out).
Out = 4
```

## 58. T-count (magic) of c(1,[s(0)])

Category: `magic/tcount`

```prolog
?- tcount(c(1,[s(0)]),Out).
Out = 0
```

## 59. Energy (gates + 3 x T-count) of c(1,[s(0)])

Category: `magic/energy`

```prolog
?- energy(c(1,[s(0)]),Out).
Out = 1
```

## 60. T-count (magic) of c(1,[t(0),t(0)])

Category: `magic/tcount`

```prolog
?- tcount(c(1,[t(0),t(0)]),Out).
Out = 2
```

## 61. Energy (gates + 3 x T-count) of c(1,[t(0),t(0)])

Category: `magic/energy`

```prolog
?- energy(c(1,[t(0),t(0)]),Out).
Out = 8
```

## 62. T-count (magic) of c(1,[rz(0,3),h(0),rz(0,5)])

Category: `magic/tcount`

```prolog
?- tcount(c(1,[rz(0,3),h(0),rz(0,5)]),Out).
Out = 2
```

## 63. Energy (gates + 3 x T-count) of c(1,[rz(0,3),h(0),rz(0,5)])

Category: `magic/energy`

```prolog
?- energy(c(1,[rz(0,3),h(0),rz(0,5)]),Out).
Out = 9
```

## 64. T-count (magic) of c(2,[t(0),cnot(0,1),tdg(1)])

Category: `magic/tcount`

```prolog
?- tcount(c(2,[t(0),cnot(0,1),tdg(1)]),Out).
Out = 2
```

## 65. Energy (gates + 3 x T-count) of c(2,[t(0),cnot(0,1),tdg(1)])

Category: `magic/energy`

```prolog
?- energy(c(2,[t(0),cnot(0,1),tdg(1)]),Out).
Out = 9
```

## 66. T-count (magic) of c(2,[])

Category: `magic/tcount`

```prolog
?- tcount(c(2,[]),Out).
Out = 0
```

## 67. Energy (gates + 3 x T-count) of c(2,[])

Category: `magic/energy`

```prolog
?- energy(c(2,[]),Out).
Out = 0
```

## 68. T-count (magic) of c(3,[h(0),h(1),h(2)])

Category: `magic/tcount`

```prolog
?- tcount(c(3,[h(0),h(1),h(2)]),Out).
Out = 0
```

## 69. Energy (gates + 3 x T-count) of c(3,[h(0),h(1),h(2)])

Category: `magic/energy`

```prolog
?- energy(c(3,[h(0),h(1),h(2)]),Out).
Out = 3
```

## 70. T-count (magic) of c(2,[rz(1,7),rz(1,6),rz(1,5),z(0)])

Category: `magic/tcount`

```prolog
?- tcount(c(2,[rz(1,7),rz(1,6),rz(1,5),z(0)]),Out).
Out = 2
```

## 71. Energy (gates + 3 x T-count) of c(2,[rz(1,7),rz(1,6),rz(1,5),z(0)])

Category: `magic/energy`

```prolog
?- energy(c(2,[rz(1,7),rz(1,6),rz(1,5),z(0)]),Out).
Out = 10
```

## 72. T-count (magic) of c(3,[t(0),t(1),t(2),cnot(0,1),cnot(1,2),tdg(2)])

Category: `magic/tcount`

```prolog
?- tcount(c(3,[t(0),t(1),t(2),cnot(0,1),cnot(1,2),tdg(2)]),Out).
Out = 4
```

## 73. Energy (gates + 3 x T-count) of c(3,[t(0),t(1),t(2),cnot(0,1),cnot(1,2),tdg(2)])

Category: `magic/energy`

```prolog
?- energy(c(3,[t(0),t(1),t(2),cnot(0,1),cnot(1,2),tdg(2)]),Out).
Out = 18
```

## 74. T-count (magic) of c(1,[rz(0,0),rz(0,8),rz(0,9)])

Category: `magic/tcount`

```prolog
?- tcount(c(1,[rz(0,0),rz(0,8),rz(0,9)]),Out).
Out = 1
```

## 75. Energy (gates + 3 x T-count) of c(1,[rz(0,0),rz(0,8),rz(0,9)])

Category: `magic/energy`

```prolog
?- energy(c(1,[rz(0,0),rz(0,8),rz(0,9)]),Out).
Out = 6
```

## 76. Proven simplification of c(1,[t(0),t(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(1,[t(0),t(0)]),Rules,F), Out = r(Rules,F).
Out = r([fuse_phase],c(1,[rz(0,2)]))
```

## 77. Proven simplification of c(1,[h(0),h(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(1,[h(0),h(0)]),Rules,F), Out = r(Rules,F).
Out = r([cancel_h],c(1,[]))
```

## 78. Proven simplification of c(1,[x(0),t(0),x(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(1,[x(0),t(0),x(0)]),Rules,F), Out = r(Rules,F).
Out = r([],c(1,[x(0),rz(0,1),x(0)]))
```

## 79. Proven simplification of c(1,[t(0),h(0),h(0),tdg(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(1,[t(0),h(0),h(0),tdg(0)]),Rules,F), Out = r(Rules,F).
Out = r([cancel_h,fuse_phase,drop_identity],c(1,[]))
```

## 80. Proven simplification of c(1,[rz(0,0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(1,[rz(0,0)]),Rules,F), Out = r(Rules,F).
Out = r([drop_identity],c(1,[]))
```

## 81. Proven simplification of c(1,[t(0),t(0),t(0),t(0),t(0),t(0),t(0),t(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(1,[t(0),t(0),t(0),t(0),t(0),t(0),t(0),t(0)]),Rules,F), Out = r(Rules,F).
Out = r([fuse_phase,fuse_phase,fuse_phase,fuse_phase,fuse_phase,fuse_phase,fuse_phase,drop_identity],c(1,[]))
```

## 82. Proven simplification of c(2,[t(1),cnot(0,1),cnot(0,1),t(1)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),Rules,F), Out = r(Rules,F).
Out = r([cancel_cx,fuse_phase],c(2,[rz(1,2)]))
```

## 83. Proven simplification of c(2,[cnot(0,1),t(1),cnot(1,0),cnot(0,1),t(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[cnot(0,1),t(1),cnot(1,0),cnot(0,1),t(0)]),Rules,F), Out = r(Rules,F).
Out = r([],c(2,[cx(0,1),rz(1,1),cx(1,0),cx(0,1),rz(0,1)]))
```

## 84. Proven simplification of c(2,[t(0),cnot(0,1),t(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[t(0),cnot(0,1),t(0)]),Rules,F), Out = r(Rules,F).
Out = r([merge_parity],c(2,[rz(0,2),cx(0,1)]))
```

## 85. Proven simplification of c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)]),Rules,F), Out = r(Rules,F).
Out = r([merge_parity],c(2,[rz(1,2),cx(0,1),rz(1,1),cx(0,1)]))
```

## 86. Proven simplification of c(2,[cnot(0,1),t(1),cnot(1,0),t(0),cnot(1,0),cnot(0,1),t(1)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[cnot(0,1),t(1),cnot(1,0),t(0),cnot(1,0),cnot(0,1),t(1)]),Rules,F), Out = r(Rules,F).
Out = r([merge_parity],c(2,[cx(0,1),rz(1,1),cx(1,0),rz(0,2),cx(1,0),cx(0,1)]))
```

## 87. Proven simplification of c(2,[h(0),cnot(0,1),h(1),h(1),cnot(0,1),h(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[h(0),cnot(0,1),h(1),h(1),cnot(0,1),h(0)]),Rules,F), Out = r(Rules,F).
Out = r([cancel_h,cancel_cx,cancel_h],c(2,[]))
```

## 88. Proven simplification of c(2,[t(0),cnot(0,1),h(1),h(1),cnot(0,1),t(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[t(0),cnot(0,1),h(1),h(1),cnot(0,1),t(0)]),Rules,F), Out = r(Rules,F).
Out = r([cancel_h,cancel_cx,fuse_phase],c(2,[rz(0,2)]))
```

## 89. Proven simplification of c(2,[cnot(0,1),t(1),h(0),cnot(0,1),tdg(1)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[cnot(0,1),t(1),h(0),cnot(0,1),tdg(1)]),Rules,F), Out = r(Rules,F).
Out = r([],c(2,[cx(0,1),rz(1,1),h(0),cx(0,1),rz(1,7)]))
```

## 90. Proven simplification of c(3,[cnot(0,2),cnot(1,2),t(2),cnot(1,2),cnot(0,2)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(3,[cnot(0,2),cnot(1,2),t(2),cnot(1,2),cnot(0,2)]),Rules,F), Out = r(Rules,F).
Out = r([],c(3,[cx(0,2),cx(1,2),rz(2,1),cx(1,2),cx(0,2)]))
```

## 91. Proven simplification of c(3,[cnot(0,2),t(2),cnot(1,2),t(2),cnot(0,2),t(2),cnot(1,2),t(2)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(3,[cnot(0,2),t(2),cnot(1,2),t(2),cnot(0,2),t(2),cnot(1,2),t(2)]),Rules,F), Out = r(Rules,F).
Out = r([],c(3,[cx(0,2),rz(2,1),cx(1,2),rz(2,1),cx(0,2),rz(2,1),cx(1,2),rz(2,1)]))
```

## 92. Proven simplification of c(3,[t(0),t(1),cnot(0,1),cnot(1,2),cnot(0,1),t(1),cnot(1,2),t(0)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(3,[t(0),t(1),cnot(0,1),cnot(1,2),cnot(0,1),t(1),cnot(1,2),t(0)]),Rules,F), Out = r(Rules,F).
Out = r([merge_parity,merge_parity],c(3,[rz(0,2),rz(1,2),cx(0,1),cx(1,2),cx(0,1),cx(1,2)]))
```

## 93. Proven simplification of c(3,[h(2),cnot(1,2),tdg(2),cnot(0,2),t(2),cnot(1,2),tdg(2),cnot(0,2),t(1),t(2),h(2),cnot(0,1),t(0),tdg(1),cnot(0,1)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(3,[h(2),cnot(1,2),tdg(2),cnot(0,2),t(2),cnot(1,2),tdg(2),cnot(0,2),t(1),t(2),h(2),cnot(0,1),t(0),tdg(1),cnot(0,1)]),Rules,F), Out = r(Rules,F).
Out = r([],c(3,[h(2),cx(1,2),rz(2,7),cx(0,2),rz(2,1),cx(1,2),rz(2,7),cx(0,2),rz(1,1),rz(2,1),h(2),cx(0,1),rz(0,1),rz(1,7),cx(0,1)]))
```

## 94. Proven simplification of c(2,[x(0),x(0),x(1),t(1),x(1)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[x(0),x(0),x(1),t(1),x(1)]),Rules,F), Out = r(Rules,F).
Out = r([cancel_x],c(2,[x(1),rz(1,1),x(1)]))
```

## 95. Proven simplification of c(2,[rz(0,3),rz(1,5),cnot(1,0),rz(0,5),cnot(1,0),rz(0,3)])

Category: `rewrite/simplify`

```prolog
?- simplify_proved(c(2,[rz(0,3),rz(1,5),cnot(1,0),rz(0,5),cnot(1,0),rz(0,3)]),Rules,F), Out = r(Rules,F).
Out = r([merge_parity],c(2,[rz(0,6),rz(1,5),cx(1,0),rz(0,5),cx(1,0)]))
```

## 96. Proven simplification of random circuit 1

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(0),cx(0,1),cx(0,1),rz(0,2)]),Rules,F), tcount(c(2,[h(0),cx(0,1),cx(0,1),rz(0,2)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx],c(2,[h(0),rz(0,2)]),0,0)
```

## 97. Proven simplification of random circuit 2

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(0),cx(1,0),cx(0,1),h(1),h(1)]),Rules,F), tcount(c(2,[h(0),cx(1,0),cx(0,1),h(1),h(1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_h],c(2,[h(0),cx(1,0),cx(0,1)]),0,0)
```

## 98. Proven simplification of random circuit 3

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[rz(1,7),rz(1,3),cx(1,0),h(0),cx(1,2),h(1)]),Rules,F), tcount(c(3,[rz(1,7),rz(1,3),cx(1,0),h(0),cx(1,2),h(1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([fuse_phase],c(3,[rz(1,2),cx(1,0),h(0),cx(1,2),h(1)]),2,0)
```

## 99. Proven simplification of random circuit 4

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(0,1),h(1),h(0),h(1),cx(1,0),rz(0,6),cx(1,0)]),Rules,F), tcount(c(2,[cx(0,1),h(1),h(0),h(1),cx(1,0),rz(0,6),cx(1,0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_h],c(2,[cx(0,1),h(0),cx(1,0),rz(0,6),cx(1,0)]),0,0)
```

## 100. Proven simplification of random circuit 5

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[rz(1,2),cx(0,1),h(0),rz(0,1),cx(0,1),h(1),cx(1,0),cx(0,1)]),Rules,F), tcount(c(2,[rz(1,2),cx(0,1),h(0),rz(0,1),cx(0,1),h(1),cx(1,0),cx(0,1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(2,[rz(1,2),cx(0,1),h(0),rz(0,1),cx(0,1),h(1),cx(1,0),cx(0,1)]),1,1)
```

## 101. Proven simplification of random circuit 6

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[cx(0,2),cx(2,1),cx(2,1),rz(1,3),rz(2,3),h(0),rz(0,2),rz(0,7),h(0)]),Rules,F), tcount(c(3,[cx(0,2),cx(2,1),cx(2,1),rz(1,3),rz(2,3),h(0),rz(0,2),rz(0,7),h(0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,fuse_phase],c(3,[cx(0,2),rz(1,3),rz(2,3),h(0),rz(0,1),h(0)]),3,3)
```

## 102. Proven simplification of random circuit 7

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(0,1),cx(0,1),rz(1,4),cx(0,1),cx(0,1),rz(1,5),cx(1,0),h(0),cx(1,0),rz(0,5)]),Rules,F), tcount(c(2,[cx(0,1),cx(0,1),rz(1,4),cx(0,1),cx(0,1),rz(1,5),cx(1,0),h(0),cx(1,0),rz(0,5)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,cancel_cx,fuse_phase],c(2,[rz(1,1),cx(1,0),h(0),cx(1,0),rz(0,5)]),2,2)
```

## 103. Proven simplification of random circuit 8

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(1),cx(0,1),cx(0,1),cx(0,1),rz(0,3),cx(1,0),h(1),rz(0,6),cx(0,1),h(0),cx(0,1)]),Rules,F), tcount(c(2,[h(1),cx(0,1),cx(0,1),cx(0,1),rz(0,3),cx(1,0),h(1),rz(0,6),cx(0,1),h(0),cx(0,1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx],c(2,[h(1),cx(0,1),rz(0,3),cx(1,0),h(1),rz(0,6),cx(0,1),h(0),cx(0,1)]),1,1)
```

## 104. Proven simplification of random circuit 9

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[cx(2,0),cx(2,1),cx(0,1),cx(2,1),cx(2,0),rz(2,7),rz(1,6),rz(0,3),h(0),rz(2,3),cx(1,0),rz(0,2)]),Rules,F), tcount(c(3,[cx(2,0),cx(2,1),cx(0,1),cx(2,1),cx(2,0),rz(2,7),rz(1,6),rz(0,3),h(0),rz(2,3),cx(1,0),rz(0,2)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([fuse_phase],c(3,[cx(2,0),cx(2,1),cx(0,1),cx(2,1),cx(2,0),rz(2,2),rz(1,6),rz(0,3),h(0),cx(1,0),rz(0,2)]),3,1)
```

## 105. Proven simplification of random circuit 10

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(0,1),cx(0,1),cx(0,1),h(0)]),Rules,F), tcount(c(2,[cx(0,1),cx(0,1),cx(0,1),h(0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx],c(2,[cx(0,1),h(0)]),0,0)
```

## 106. Proven simplification of random circuit 11

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(0,1),cx(1,0),cx(0,1),cx(0,1),rz(1,7)]),Rules,F), tcount(c(2,[cx(0,1),cx(1,0),cx(0,1),cx(0,1),rz(1,7)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx],c(2,[cx(0,1),cx(1,0),rz(1,7)]),1,1)
```

## 107. Proven simplification of random circuit 12

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[cx(1,0),rz(1,6),cx(2,1),h(0),cx(1,0),h(0)]),Rules,F), tcount(c(3,[cx(1,0),rz(1,6),cx(2,1),h(0),cx(1,0),h(0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(3,[cx(1,0),rz(1,6),cx(2,1),h(0),cx(1,0),h(0)]),0,0)
```

## 108. Proven simplification of random circuit 13

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(1),cx(0,1),rz(1,5),cx(1,0),cx(0,1),cx(1,0),cx(1,0)]),Rules,F), tcount(c(2,[h(1),cx(0,1),rz(1,5),cx(1,0),cx(0,1),cx(1,0),cx(1,0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx],c(2,[h(1),cx(0,1),rz(1,5),cx(1,0),cx(0,1)]),1,1)
```

## 109. Proven simplification of random circuit 14

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[rz(1,3),rz(1,5),rz(0,4),rz(1,1),h(1),h(1),h(1),rz(1,5)]),Rules,F), tcount(c(2,[rz(1,3),rz(1,5),rz(0,4),rz(1,1),h(1),h(1),h(1),rz(1,5)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([fuse_phase,drop_identity,cancel_h],c(2,[rz(0,4),rz(1,1),h(1),rz(1,5)]),4,2)
```

## 110. Proven simplification of random circuit 15

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[cx(0,1),rz(1,6),cx(0,2),rz(0,4),cx(2,0),cx(2,1),h(2),cx(1,2),rz(0,6)]),Rules,F), tcount(c(3,[cx(0,1),rz(1,6),cx(0,2),rz(0,4),cx(2,0),cx(2,1),h(2),cx(1,2),rz(0,6)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(3,[cx(0,1),rz(1,6),cx(0,2),rz(0,4),cx(2,0),cx(2,1),h(2),cx(1,2),rz(0,6)]),0,0)
```

## 111. Proven simplification of random circuit 16

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[rz(1,1),cx(1,0),rz(0,4),h(0),cx(0,1),rz(1,3),cx(0,1),cx(1,0),cx(1,0),cx(0,1)]),Rules,F), tcount(c(2,[rz(1,1),cx(1,0),rz(0,4),h(0),cx(0,1),rz(1,3),cx(0,1),cx(1,0),cx(1,0),cx(0,1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,cancel_cx],c(2,[rz(1,1),cx(1,0),rz(0,4),h(0),cx(0,1),rz(1,3)]),2,2)
```

## 112. Proven simplification of random circuit 17

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(1),cx(0,1),cx(0,1),cx(0,1),rz(0,2),rz(0,7),rz(0,3),cx(1,0),h(1),cx(0,1),rz(0,3)]),Rules,F), tcount(c(2,[h(1),cx(0,1),cx(0,1),cx(0,1),rz(0,2),rz(0,7),rz(0,3),cx(1,0),h(1),cx(0,1),rz(0,3)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,fuse_phase,fuse_phase],c(2,[h(1),cx(0,1),rz(0,4),cx(1,0),h(1),cx(0,1),rz(0,3)]),3,1)
```

## 113. Proven simplification of random circuit 18

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[h(1),cx(1,0),rz(2,1),cx(1,2),cx(1,2),cx(1,0),h(1),rz(2,2),rz(2,3),cx(0,2),cx(2,0),cx(2,0)]),Rules,F), tcount(c(3,[h(1),cx(1,0),rz(2,1),cx(1,2),cx(1,2),cx(1,0),h(1),rz(2,2),rz(2,3),cx(0,2),cx(2,0),cx(2,0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,cancel_cx,cancel_h,fuse_phase,fuse_phase,cancel_cx],c(3,[rz(2,6),cx(0,2)]),2,0)
```

## 114. Proven simplification of random circuit 19

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(1,0),h(0),cx(0,1),h(0)]),Rules,F), tcount(c(2,[cx(1,0),h(0),cx(0,1),h(0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(2,[cx(1,0),h(0),cx(0,1),h(0)]),0,0)
```

## 115. Proven simplification of random circuit 20

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[rz(0,1),h(1),rz(0,2),h(0),cx(1,0)]),Rules,F), tcount(c(2,[rz(0,1),h(1),rz(0,2),h(0),cx(1,0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([fuse_phase],c(2,[rz(0,3),h(1),h(0),cx(1,0)]),1,1)
```

## 116. Proven simplification of random circuit 21

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[h(2),cx(2,0),h(0),cx(0,1),rz(1,2),cx(1,2)]),Rules,F), tcount(c(3,[h(2),cx(2,0),h(0),cx(0,1),rz(1,2),cx(1,2)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(3,[h(2),cx(2,0),h(0),cx(0,1),rz(1,2),cx(1,2)]),0,0)
```

## 117. Proven simplification of random circuit 22

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(1,0),h(1),cx(1,0),h(1),cx(0,1),cx(1,0),cx(0,1)]),Rules,F), tcount(c(2,[cx(1,0),h(1),cx(1,0),h(1),cx(0,1),cx(1,0),cx(0,1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(2,[cx(1,0),h(1),cx(1,0),h(1),cx(0,1),cx(1,0),cx(0,1)]),0,0)
```

## 118. Proven simplification of random circuit 23

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(1,0),cx(0,1),cx(1,0),cx(1,0),h(0),rz(1,4),rz(1,7),cx(0,1)]),Rules,F), tcount(c(2,[cx(1,0),cx(0,1),cx(1,0),cx(1,0),h(0),rz(1,4),rz(1,7),cx(0,1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,fuse_phase],c(2,[cx(1,0),cx(0,1),h(0),rz(1,3),cx(0,1)]),1,1)
```

## 119. Proven simplification of random circuit 24

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[cx(2,1),cx(0,2),cx(1,0),h(1),cx(1,2),cx(2,1),rz(1,5),h(0),cx(1,2)]),Rules,F), tcount(c(3,[cx(2,1),cx(0,2),cx(1,0),h(1),cx(1,2),cx(2,1),rz(1,5),h(0),cx(1,2)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(3,[cx(2,1),cx(0,2),cx(1,0),h(1),cx(1,2),cx(2,1),rz(1,5),h(0),cx(1,2)]),1,1)
```

## 120. Proven simplification of random circuit 25

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[rz(0,3),rz(0,6),cx(1,0),cx(1,0),h(0),rz(1,6),rz(1,6),rz(0,5),rz(1,3),cx(0,1)]),Rules,F), tcount(c(2,[rz(0,3),rz(0,6),cx(1,0),cx(1,0),h(0),rz(1,6),rz(1,6),rz(0,5),rz(1,3),cx(0,1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([fuse_phase,cancel_cx,fuse_phase,fuse_phase],c(2,[rz(0,1),h(0),rz(1,7),rz(0,5),cx(0,1)]),3,3)
```

## 121. Proven simplification of random circuit 26

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(1),h(1),cx(0,1),cx(0,1),cx(1,0),cx(1,0),h(1),cx(0,1),h(1),h(1),h(1)]),Rules,F), tcount(c(2,[h(1),h(1),cx(0,1),cx(0,1),cx(1,0),cx(1,0),h(1),cx(0,1),h(1),h(1),h(1)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_h,cancel_cx,cancel_cx,cancel_h],c(2,[h(1),cx(0,1),h(1)]),0,0)
```

## 122. Proven simplification of random circuit 27

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[rz(2,3),rz(0,7),rz(0,2),cx(0,2),h(1),h(1),h(1),cx(1,0),h(1),cx(2,0),cx(2,1),rz(1,5)]),Rules,F), tcount(c(3,[rz(2,3),rz(0,7),rz(0,2),cx(0,2),h(1),h(1),h(1),cx(1,0),h(1),cx(2,0),cx(2,1),rz(1,5)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([fuse_phase,cancel_h],c(3,[rz(2,3),rz(0,1),cx(0,2),h(1),cx(1,0),h(1),cx(2,0),cx(2,1),rz(1,5)]),3,3)
```

## 123. Proven simplification of random circuit 28

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[cx(1,0),cx(1,0),cx(1,0),cx(1,0)]),Rules,F), tcount(c(2,[cx(1,0),cx(1,0),cx(1,0),cx(1,0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([cancel_cx,cancel_cx],c(2,[]),0,0)
```

## 124. Proven simplification of random circuit 29

Category: `rewrite/random`

```prolog
?- simplify_proved(c(2,[h(1),cx(1,0),cx(0,1),h(1),cx(1,0)]),Rules,F), tcount(c(2,[h(1),cx(1,0),cx(0,1),h(1),cx(1,0)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(2,[h(1),cx(1,0),cx(0,1),h(1),cx(1,0)]),0,0)
```

## 125. Proven simplification of random circuit 30

Category: `rewrite/random`

```prolog
?- simplify_proved(c(3,[h(1),cx(1,0),cx(2,0),cx(0,2),cx(2,1),h(2)]),Rules,F), tcount(c(3,[h(1),cx(1,0),cx(2,0),cx(0,2),cx(2,1),h(2)]),T0), tcount(F,T1), Out = r(Rules,F,T0,T1).
Out = r([],c(3,[h(1),cx(1,0),cx(2,0),cx(0,2),cx(2,1),h(2)]),0,0)
```

## 126. Drawing of c(1,[h(0),t(0),tdg(0)])

Category: `visual/render`

```prolog
?- render(c(1,[h(0),t(0),tdg(0)]),Out).
Out = ['q0: -H---T---Td-']
```

## 127. Drawing of c(2,[h(0),cnot(0,1),t(1)])

Category: `visual/render`

```prolog
?- render(c(2,[h(0),cnot(0,1),t(1)]),Out).
Out = ['q0: -H---*------','q1: -----+---T--']
```

## 128. Drawing of c(2,[cnot(1,0),s(0),sdg(1)])

Category: `visual/render`

```prolog
?- render(c(2,[cnot(1,0),s(0),sdg(1)]),Out).
Out = ['q0: -+---S------','q1: -*-------Sd-']
```

## 129. Drawing of c(3,[x(0),cnot(0,2),rz(1,3),z(2),rz(0,5)])

Category: `visual/render`

```prolog
?- render(c(3,[x(0),cnot(0,2),rz(1,3),z(2),rz(0,5)]),Out).
Out = ['q0: -X---*-----------R5-','q1: ---------R3---------','q2: -----+-------Z------']
```

## 130. Drawing of c(2,[])

Category: `visual/render`

```prolog
?- render(c(2,[]),Out).
Out = ['q0: ','q1: ']
```

## 131. Drawing of c(3,[h(2),cnot(1,2),tdg(2),cnot(0,2),t(2)])

Category: `visual/render`

```prolog
?- render(c(3,[h(2),cnot(1,2),tdg(2),cnot(0,2),t(2)]),Out).
Out = ['q0: -------------*------','q1: -----*--------------','q2: -H---+---Td--+---T--']
```

## 132. Drawing of c(1,[rz(0,0),rz(0,6)])

Category: `visual/render`

```prolog
?- render(c(1,[rz(0,0),rz(0,6)]),Out).
Out = ['q0: -I---Sd-']
```

## 133. Drawing of c(2,[cnot(0,1),cnot(1,0),cnot(0,1)])

Category: `visual/render`

```prolog
?- render(c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),Out).
Out = ['q0: -*---+---*--','q1: -+---*---+--']
```

## 134. Drawing of c(3,[t(0),t(1),t(2)])

Category: `visual/render`

```prolog
?- render(c(3,[t(0),t(1),t(2)]),Out).
Out = ['q0: -T----------','q1: -----T------','q2: ---------T--']
```

## 135. Drawing of c(2,[x(1),h(0),rz(1,4)])

Category: `visual/render`

```prolog
?- render(c(2,[x(1),h(0),rz(1,4)]),Out).
Out = ['q0: -----H------','q1: -X-------Z--']
```

## 136. Step-by-step drawings while simplifying c(1,[t(0),h(0),h(0),t(0)])

Category: `visual/trace`

```prolog
?- trace_frames(c(1,[t(0),h(0),h(0),t(0)]),Out).
Out = [frame(start,['q0: -T---H---H---T--']),frame(cancel_h,['q0: -T---T--']),frame(fuse_phase,['q0: -S--'])]
```

## 137. Step-by-step drawings while simplifying c(2,[t(1),cnot(0,1),cnot(0,1),t(1)])

Category: `visual/trace`

```prolog
?- trace_frames(c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),Out).
Out = [frame(start,['q0: -----*---*------','q1: -T---+---+---T--']),frame(cancel_cx,['q0: --------','q1: -T---T--']),frame(fuse_phase,['q0: ----','q1: -S--'])]
```

## 138. Step-by-step drawings while simplifying c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)])

Category: `visual/trace`

```prolog
?- trace_frames(c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)]),Out).
Out = [frame(start,['q0: -----*-------*------','q1: -T---+---T---+---T--']),frame(merge_parity,['q0: -----*-------*--','q1: -S---+---T---+--'])]
```

## 139. Step-by-step drawings while simplifying c(2,[x(0),cnot(0,1),cnot(0,1),x(0)])

Category: `visual/trace`

```prolog
?- trace_frames(c(2,[x(0),cnot(0,1),cnot(0,1),x(0)]),Out).
Out = [frame(start,['q0: -X---*---*---X--','q1: -----+---+------']),frame(cancel_cx,['q0: -X---X--','q1: --------']),frame(cancel_x,['q0: ','q1: '])]
```

## 140. Step-by-step drawings while simplifying c(3,[cnot(0,2),t(2),cnot(1,2),cnot(1,2),cnot(0,2),tdg(0)])

Category: `visual/trace`

```prolog
?- trace_frames(c(3,[cnot(0,2),t(2),cnot(1,2),cnot(1,2),cnot(0,2),tdg(0)]),Out).
Out = [frame(start,['q0: -*---------------*---Td-','q1: ---------*---*----------','q2: -+---T---+---+---+------']),frame(cancel_cx,['q0: -*-------*---Td-','q1: ----------------','q2: -+---T---+------'])]
```

## 141. LZ78 phrase count of ''

Category: `compress/lz78`

```prolog
?- lz78('',Out).
Out = 0
```

## 142. LZ78 phrase count of a

Category: `compress/lz78`

```prolog
?- lz78(a,Out).
Out = 1
```

## 143. LZ78 phrase count of aaaa

Category: `compress/lz78`

```prolog
?- lz78(aaaa,Out).
Out = 3
```

## 144. LZ78 phrase count of abababab

Category: `compress/lz78`

```prolog
?- lz78(abababab,Out).
Out = 5
```

## 145. LZ78 phrase count of abcabcabcabc

Category: `compress/lz78`

```prolog
?- lz78(abcabcabcabc,Out).
Out = 7
```

## 146. LZ78 phrase count of 'the cat sat on the mat'

Category: `compress/lz78`

```prolog
?- lz78('the cat sat on the mat',Out).
Out = 15
```

## 147. LZ78 phrase count of 'h0 h0 cx01 cx01'

Category: `compress/lz78`

```prolog
?- lz78('h0 h0 cx01 cx01',Out).
Out = 9
```

## 148. LZ78 phrase count of 'rz0_1 rz0_1 rz0_1 rz0_1'

Category: `compress/lz78`

```prolog
?- lz78('rz0_1 rz0_1 rz0_1 rz0_1',Out).
Out = 14
```

## 149. LZ78 phrase count of abcdefgh

Category: `compress/lz78`

```prolog
?- lz78(abcdefgh,Out).
Out = 8
```

## 150. LZ78 phrase count of mississippi

Category: `compress/lz78`

```prolog
?- lz78(mississippi,Out).
Out = 8
```

## 151. Normalised compression distance between abcabc and abcabd

Category: `compress/ncd`

```prolog
?- ncd(abcabc,abcabd,Out).
Out = 2/5
```

## 152. Normalised compression distance between abcabc and abcabc

Category: `compress/ncd`

```prolog
?- ncd(abcabc,abcabc,Out).
Out = 2/5
```

## 153. Normalised compression distance between aaaa and bbbb

Category: `compress/ncd`

```prolog
?- ncd(aaaa,bbbb,Out).
Out = 2/3
```

## 154. Normalised compression distance between '' and abc

Category: `compress/ncd`

```prolog
?- ncd('',abc,Out).
Out = 1/1
```

## 155. Normalised compression distance between 'the cat sat' and 'the cat sat on the mat'

Category: `compress/ncd`

```prolog
?- ncd('the cat sat','the cat sat on the mat',Out).
Out = 11/15
```

## 156. Normalised compression distance between 'h0 cx01 rz1_1' and 'h0 cx01 rz1_7'

Category: `compress/ncd`

```prolog
?- ncd('h0 cx01 rz1_1','h0 cx01 rz1_7',Out).
Out = 6/11
```

## 157. Normalised compression distance between mississippi and missouri

Category: `compress/ncd`

```prolog
?- ncd(mississippi,missouri,Out).
Out = 3/4
```

## 158. Normalised compression distance between abababab and babababa

Category: `compress/ncd`

```prolog
?- ncd(abababab,babababa,Out).
Out = 2/5
```

## 159. Normalised compression distance between xyz and abc

Category: `compress/ncd`

```prolog
?- ncd(xyz,abc,Out).
Out = 1/1
```

## 160. Normalised compression distance between 'rz0_1 cx01 rz1_1' and 'cx01 rz1_1 rz0_1'

Category: `compress/ncd`

```prolog
?- ncd('rz0_1 cx01 rz1_1','cx01 rz1_1 rz0_1',Out).
Out = 7/12
```

## 161. Normalised compression distance between thermo and thermodynamic

Category: `compress/ncd`

```prolog
?- ncd(thermo,thermodynamic,Out).
Out = 3/4
```

## 162. Normalised compression distance between a and a

Category: `compress/ncd`

```prolog
?- ncd(a,a,Out).
Out = 1/1
```

## 163. Contexts ranked by compression distance to 'the cat sat'

Category: `retrieve/rank`

```prolog
?- rank('the cat sat',[a-'the dog ran',b-'the cat sat down',c-'a bird flew'],Out).
Out = [b,a,c]
```

## 164. Contexts ranked by compression distance to 'h0 cx01 rz1_1'

Category: `retrieve/rank`

```prolog
?- rank('h0 cx01 rz1_1',[bell-'h0 cx01',tgate-rz1_1,mixed-'h0 cx01 rz1_1 h0'],Out).
Out = [mixed,bell,tgate]
```

## 165. Contexts ranked by compression distance to abcabc

Category: `retrieve/rank`

```prolog
?- rank(abcabc,[p-xyzxyz,q-abcabc,r-abcxyz],Out).
Out = [q,r,p]
```

## 166. Contexts ranked by compression distance to compression

Category: `retrieve/rank`

```prolog
?- rank(compression,[t1-compress,t2-expression,t3-decompression],Out).
Out = [t1,t2,t3]
```

## 167. Contexts ranked by compression distance to aaaa

Category: `retrieve/rank`

```prolog
?- rank(aaaa,[x-bbbb,y-cccc,z-dddd],Out).
Out = [x,y,z]
```

## 168. Contexts ranked by compression distance to 'rz0_1 rz0_1'

Category: `retrieve/rank`

```prolog
?- rank('rz0_1 rz0_1',[s-rz0_2,tt-'rz0_1 rz0_1',id-''],Out).
Out = [tt,s,id]
```

## 169. Contexts ranked by compression distance to 'magic circuit'

Category: `retrieve/rank`

```prolog
?- rank('magic circuit',[m1-'magic square',m2-'logic circuit',m3-'magic circuits'],Out).
Out = [m3,m2,m1]
```

## 170. Contexts ranked by compression distance to mississippi

Category: `retrieve/rank`

```prolog
?- rank(mississippi,[a-missouri,b-'mississippi river',c-misty],Out).
Out = [a,b,c]
```

## 171. Library circuits with exactly the same matrix as c(2,[h(0),h(1),h(1),cnot(0,1)])

Category: `retrieve/exact`

```prolog
?- retrieve_exact(c(2,[h(0),h(1),h(1),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = [bell]
```

## 172. Library circuits with exactly the same matrix as c(2,[t(1),t(0)])

Category: `retrieve/exact`

```prolog
?- retrieve_exact(c(2,[t(1),t(0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = [tpair]
```

## 173. Library circuits with exactly the same matrix as c(2,[cnot(1,0),cnot(0,1),cnot(1,0)])

Category: `retrieve/exact`

```prolog
?- retrieve_exact(c(2,[cnot(1,0),cnot(0,1),cnot(1,0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = [swap]
```

## 174. Library circuits with exactly the same matrix as c(2,[t(0),t(0),cnot(0,1)])

Category: `retrieve/exact`

```prolog
?- retrieve_exact(c(2,[t(0),t(0),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = [phase]
```

## 175. Library circuits with exactly the same matrix as c(2,[h(0),h(0),x(1),x(1)])

Category: `retrieve/exact`

```prolog
?- retrieve_exact(c(2,[h(0),h(0),x(1),x(1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = [ident]
```

## 176. Library circuits with exactly the same matrix as c(2,[cnot(0,1),s(0)])

Category: `retrieve/exact`

```prolog
?- retrieve_exact(c(2,[cnot(0,1),s(0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = [phase]
```

## 177. Library circuit whose simplified text equals that of c(2,[h(0),h(1),h(1),cnot(0,1)])

Category: `retrieve/normal_form`

```prolog
?- retrieve_normal_form(c(2,[h(0),h(1),h(1),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = bell
```

## 178. Library circuit whose simplified text equals that of c(2,[t(1),t(0)])

Category: `retrieve/normal_form`

```prolog
?- retrieve_normal_form(c(2,[t(1),t(0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = tpair
```

## 179. Library circuit whose simplified text equals that of c(2,[cnot(1,0),cnot(0,1),cnot(1,0)])

Category: `retrieve/normal_form`

```prolog
?- retrieve_normal_form(c(2,[cnot(1,0),cnot(0,1),cnot(1,0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = swap
```

## 180. Best text match (no simplification) for c(2,[h(0),h(1),h(1),cnot(0,1)])

Category: `retrieve/surface`

```prolog
?- retrieve_surface(c(2,[h(0),h(1),h(1),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = bell
```

## 181. Best text match after simplification for c(2,[h(0),h(1),h(1),cnot(0,1)])

Category: `retrieve/compressed`

```prolog
?- retrieve_compressed(c(2,[h(0),h(1),h(1),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = swap
```

## 182. Best text match (no simplification) for c(2,[t(1),t(0)])

Category: `retrieve/surface`

```prolog
?- retrieve_surface(c(2,[t(1),t(0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = tpair
```

## 183. Best text match after simplification for c(2,[t(1),t(0)])

Category: `retrieve/compressed`

```prolog
?- retrieve_compressed(c(2,[t(1),t(0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = tpair
```

## 184. Best text match (no simplification) for c(2,[cnot(1,0),cnot(0,1),cnot(1,0)])

Category: `retrieve/surface`

```prolog
?- retrieve_surface(c(2,[cnot(1,0),cnot(0,1),cnot(1,0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = swap
```

## 185. Best text match after simplification for c(2,[cnot(1,0),cnot(0,1),cnot(1,0)])

Category: `retrieve/compressed`

```prolog
?- retrieve_compressed(c(2,[cnot(1,0),cnot(0,1),cnot(1,0)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = swap
```

## 186. Best text match (no simplification) for c(2,[t(0),t(0),cnot(0,1)])

Category: `retrieve/surface`

```prolog
?- retrieve_surface(c(2,[t(0),t(0),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = tpair
```

## 187. Best text match after simplification for c(2,[t(0),t(0),cnot(0,1)])

Category: `retrieve/compressed`

```prolog
?- retrieve_compressed(c(2,[t(0),t(0),cnot(0,1)]),[bell-c(2,[h(0),cnot(0,1)]),tpair-c(2,[t(0),t(1)]),swap-c(2,[cnot(0,1),cnot(1,0),cnot(0,1)]),phase-c(2,[s(0),cnot(0,1)]),ident-c(2,[])],Out).
Out = phase
```

## 188. Retrieval accuracy: 60 disguised queries, 12 circuits (surface, compressed, normal form, exact)

Category: `experiment/retrieval`

```prolog
?- experiment(Out).
Out = hits(7,40,59,60)
```

## 189. Retrieval accuracy: 30 queries, 8 three-qubit circuits

Category: `experiment/retrieval`

```prolog
?- experiment(8,30,99,3,5,2,Out).
Out = hits(6,23,30,30)
```

## 190. Total T-count of 40 random 3-qubit cx/rz circuits, before and after

Category: `experiment/tcount`

```prolog
?- tcount_benchmark(B,A), Out = B-A.
Out = '-'(154,76)
```

## 191. Total T-count of 20 random 2-qubit cx/rz circuits, before and after

Category: `experiment/tcount`

```prolog
?- tcount_benchmark(20,5,2,10,B,A), Out = B-A.
Out = '-'(44,20)
```

## 192. Random 2-qubit circuit of 5 gates from seed 1

Category: `experiment/generator`

```prolog
?- random_circuit(1,2,5,Out,_).
Out = c(2,[cx(0,1),cx(1,0),cx(1,0),cx(1,0),h(0)])
```

## 193. Random 2-qubit circuit of 5 gates from seed 2

Category: `experiment/generator`

```prolog
?- random_circuit(2,2,5,Out,_).
Out = c(2,[h(1),cx(0,1),cx(0,1),cx(1,0),cx(0,1)])
```

## 194. Random 2-qubit circuit of 5 gates from seed 3

Category: `experiment/generator`

```prolog
?- random_circuit(3,2,5,Out,_).
Out = c(2,[cx(1,0),h(0),h(1),cx(0,1),rz(0,2)])
```

## 195. Every step on 2-gate circuits over 1 qubits (phases [0,1,2,3,4,5,6,7]) checked exactly

Category: `proof/rules`

```prolog
?- prove_rules(1,2,[0,1,2,3,4,5,6,7],Out).
Out = 70
```

## 196. Every step on 2-gate circuits over 2 qubits (phases [0,1,2,4,7]) checked exactly

Category: `proof/rules`

```prolog
?- prove_rules(2,2,[0,1,2,4,7],Out).
Out = 98
```

## 197. Every step on 3-gate circuits over 2 qubits (phases [0,1,7]) checked exactly

Category: `proof/rules`

```prolog
?- prove_rules(2,3,[0,1,7],Out).
Out = 1042
```

## 198. Every step on 2-gate circuits over 3 qubits (phases [0,1]) checked exactly

Category: `proof/rules`

```prolog
?- prove_rules(3,2,[0,1],Out).
Out = 114
```

## 199. Commutativity, zero and negation checked on 162 elements

Category: `proof/ring`

```prolog
?- ring_laws([-1,0,1],Out).
Out = 26244
```

## 200. Associativity checked on 32 elements

Category: `proof/ring`

```prolog
?- ring_assoc([0,1],Out).
Out = 32768
```

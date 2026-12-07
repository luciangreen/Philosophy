import certify_run as c
c.run(3, c.sample(3, 8, 1500, 31), 6, 'sample n=3 L=8 seed 31 E<=6')
c.run(3, c.sample(3, 5, 2000, 23), 6, 'sample n=3 L=5 seed 23 E<=6')
c.run(3, c.sample(3, 7, 1500, 29), 6, 'sample n=3 L=7 seed 29 E<=6')
c.run(2, c.sample(2, 7, 2000, 17), 7, 'sample n=2 L=7 seed 17 E<=7')
c.run(2, c.sample(2, 8, 2000, 37), 7, 'sample n=2 L=8 seed 37 E<=7')
c.run(3, c.sample(3, 6, 1500, 41), 6, 'sample n=3 L=6 seed 41 E<=6')

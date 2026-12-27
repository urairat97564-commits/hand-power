import sys, os
name, clip, dist, tz, n, az = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
os.environ['COLS'] = str(n); os.environ['W'] = os.environ.get('W', '260'); os.execv(sys.executable, [sys.executable, 'view.py', name, f'o/g_{name}_{clip}.png', '0', ';'.join(f'{az} 6 {dist} {tz} {clip} {i / n}' for i in range(n))])

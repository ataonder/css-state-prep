// AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
// localopt.cpp -- local improvement of a CNOT-only CSS preparation circuit by exact window resynthesis.
//
// Reverse view (as in cssprep.cpp): wire q carries column v[q] of a generator matrix, a reverse gate (c,t)
// does v[t] ^= v[c], the circuit is correct iff it ends with n-r zero columns.
//
// Move: pick a position p and a small wire set Q (<= 8 wires).  Collect the gates at positions >= p that lie
// inside Q and can be commuted back to position p (two CNOTs commute unless the control of one is the target
// of the other).  The k collected gates map the tuple a = v_p[Q] to a tuple b.  A bidirectional breadth-first
// search over tuples (moves: all CNOTs inside Q; states compared as multisets, so wire permutations inside Q
// are free) finds a shortest gate sequence from a to a permutation of b.  If it is shorter than k the window
// is replaced (later gates are relabelled by the permutation); if it has length k a random shortest sequence
// replaces the window (plateau move).  In addition single gates are deleted whenever the circuit stays correct.
// Every accepted circuit is re-simulated from scratch; the final result must still pass both checkers.
//
// Build: g++ -O3 -march=native -o localopt localopt.cpp       (n <= 64, r <= 64)
// Run:   localopt -gen G.gen -in a.gates -out b.gates [-seed 1] [-time 60] [-mmax 7] [-cap 300000] [-kmax 10]
#include <bits/stdc++.h>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
struct Gt { int c, t; };
static int n, r, goal;
static vector<u64> cols;
static u64 rs = 88172645463325252ULL;
static inline u64 rnd() { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline u64 mix(u64 x) { x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }

static int zeros_after(const vector<Gt>& R) {
  u64 v[64]; for (int q = 0; q < n; q++) v[q] = cols[q];
  for (const Gt& g : R) v[g.t] ^= v[g.c];
  int z = 0; for (int q = 0; q < n; q++) z += !v[q]; return z;
}
static bool valid(const vector<Gt>& R) { return zeros_after(R) == goal; }

static const int MM = 8;
struct St { u64 v[MM]; int par; uint8_t c, t; };
struct HT {   // open addressing, key 0 = empty, cleared through the list of used slots
  vector<u64> k; vector<int> v; vector<u32> used; u64 mask;
  void init(size_t cap) { size_t s = 1; while (s < 2 * cap + 16) s <<= 1; k.assign(s, 0); v.assign(s, 0); mask = s - 1; used.clear(); }
  void clear() { for (u32 i : used) k[i] = 0; used.clear(); }
  int find(u64 key) const { u64 i = mix(key) & mask; while (k[i]) { if (k[i] == key) return v[i]; i = (i + 1) & mask; } return -1; }
  void put(u64 key, int val) { u64 i = mix(key) & mask; while (k[i]) i = (i + 1) & mask; k[i] = key; v[i] = val; used.push_back((u32)i); }
};
struct Side { vector<St> s; HT h; int lo, hi, depth; };
static Side SF, SB;
static inline u64 skey(const St& x, int m) {
  u64 a[MM]; for (int i = 0; i < m; i++) a[i] = x.v[i];
  for (int i = 1; i < m; i++) { u64 y = a[i]; int j = i - 1; while (j >= 0 && a[j] > y) { a[j + 1] = a[j]; j--; } a[j + 1] = y; }
  u64 h = 0x9e3779b97f4a7c15ULL; for (int i = 0; i < m; i++) h = mix(h ^ a[i]) + 0x1234567ULL * (i + 1);
  return h | 1;
}

// shortest sequence from a to a permutation of b inside m wires, total length <= maxTotal.
// On success: seq = gates on local labels, sinv[q] = local label that now carries the old value b[q].
static bool resynth(int m, const u64* a, const u64* b, int maxTotal, size_t cap, vector<Gt>& seq, int* sinv) {
  SF.s.clear(); SB.s.clear(); SF.h.clear(); SB.h.clear();
  St x; memset(&x, 0, sizeof x); x.par = -1; for (int i = 0; i < m; i++) x.v[i] = a[i]; SF.s.push_back(x); SF.h.put(skey(x, m), 0);
  St y; memset(&y, 0, sizeof y); y.par = -1; for (int i = 0; i < m; i++) y.v[i] = b[i]; SB.s.push_back(y); SB.h.put(skey(y, m), 0);
  SF.lo = SB.lo = 0; SF.hi = SB.hi = 1; SF.depth = SB.depth = 0;
  vector<pair<int, int>> hits;
  if (skey(x, m) == skey(y, m)) hits.push_back({0, 0});
  int mv[MM * MM][2], nm = 0; for (int c = 0; c < m; c++) for (int t = 0; t < m; t++) if (c != t) { mv[nm][0] = c; mv[nm][1] = t; nm++; }
  for (int i = nm - 1; i > 0; i--) { int j = rnd() % (i + 1); swap(mv[i][0], mv[j][0]); swap(mv[i][1], mv[j][1]); }
  while (hits.empty()) {
    if (SF.depth + SB.depth >= maxTotal) return false;
    bool fw = (SF.hi - SF.lo) <= (SB.hi - SB.lo);
    Side& A = fw ? SF : SB; Side& O = fw ? SB : SF;
    int lo = A.lo, hi = A.hi;
    for (int idx = lo; idx < hi; idx++) {
      for (int k = 0; k < nm; k++) { int c = mv[k][0], t = mv[k][1];
        if (!A.s[idx].v[c]) continue;
        St z = A.s[idx]; z.v[t] ^= z.v[c]; z.par = idx; z.c = c; z.t = t;
        u64 key = skey(z, m);
        if (A.h.find(key) >= 0) continue;
        if (A.s.size() >= cap) return false;
        int id = (int)A.s.size(); A.s.push_back(z); A.h.put(key, id);
        int o = O.h.find(key); if (o >= 0) hits.push_back(fw ? make_pair(id, o) : make_pair(o, id));
      } }
    A.lo = hi; A.hi = (int)A.s.size(); A.depth++;
    if (A.lo == A.hi && hits.empty()) return false;
  }
  pair<int, int> h = hits[rnd() % hits.size()];
  const St& X = SF.s[h.first]; const St& Y = SB.s[h.second];
  int sig[MM]; bool usedj[MM] = {0};
  for (int i = 0; i < m; i++) { int f = -1; for (int j = 0; j < m; j++) if (!usedj[j] && Y.v[j] == X.v[i]) { f = j; break; } if (f < 0) return false; usedj[f] = true; sig[i] = f; }
  for (int i = 0; i < m; i++) sinv[sig[i]] = i;
  seq.clear();
  for (int i = h.first; SF.s[i].par >= 0; i = SF.s[i].par) seq.push_back({SF.s[i].c, SF.s[i].t});
  reverse(seq.begin(), seq.end());
  for (int i = h.second; SB.s[i].par >= 0; i = SB.s[i].par) seq.push_back({sinv[SB.s[i].c], sinv[SB.s[i].t]});
  return true;
}

static void write_gates(const char* path, const vector<Gt>& R) {
  string tmp = string(path) + ".tmp"; FILE* f = fopen(tmp.c_str(), "w");
  for (int i = (int)R.size() - 1; i >= 0; i--) fprintf(f, "%d %d\n", R[i].c, R[i].t);
  fclose(f); rename(tmp.c_str(), path);
}

static bool delete_pass(vector<Gt>& R) {
  bool any = false;
  for (bool again = true; again;) { again = false;
    for (size_t i = 0; i < R.size(); i++) { vector<Gt> T = R; T.erase(T.begin() + i); if (valid(T)) { R = T; again = any = true; break; } } }
  return any;
}

int main(int argc, char** argv) {
  const char *gen = nullptr, *in = nullptr, *out = "out.gates"; int seed = 1, mmax = 7, kcap = 10; double tlim = 60; size_t cap = 300000;
  for (int i = 1; i < argc; i++) { string k = argv[i]; auto nx = [&]() { return argv[++i]; };
    if (k == "-gen") gen = nx(); else if (k == "-in") in = nx(); else if (k == "-out") out = nx(); else if (k == "-seed") seed = atoi(nx());
    else if (k == "-time") tlim = atof(nx()); else if (k == "-mmax") mmax = atoi(nx()); else if (k == "-cap") cap = atoll(nx()); else if (k == "-kmax") kcap = atoi(nx());
    else { fprintf(stderr, "unknown option %s\n", k.c_str()); return 1; } }
  if (!gen || !in) { fprintf(stderr, "usage: localopt -gen G.gen -in a.gates -out b.gates ...\n"); return 1; }
  FILE* f = fopen(gen, "r"); if (!f || fscanf(f, "%d %d", &n, &r) != 2 || n > 64 || r > 64) { fprintf(stderr, "bad gen file\n"); return 1; }
  cols.assign(n, 0);
  for (int i = 0; i < r; i++) { char buf[4096]; if (fscanf(f, "%4000s", buf) != 1) return 1; for (int q = 0; q < n; q++) if (buf[q] == '1') cols[q] |= 1ULL << i; }
  fclose(f);
  { // goal = n - rank
    vector<u64> b; for (int q = 0; q < n; q++) { u64 x = cols[q]; for (u64 y : b) x = min(x, x ^ y); if (x) { b.push_back(x); sort(b.rbegin(), b.rend()); } } goal = n - (int)b.size(); }
  vector<Gt> R; { FILE* g = fopen(in, "r"); if (!g) { fprintf(stderr, "cannot read %s\n", in); return 1; } int c, t; while (fscanf(g, "%d %d", &c, &t) == 2) R.push_back({c, t}); fclose(g); reverse(R.begin(), R.end()); }
  if (!valid(R)) { fprintf(stderr, "input circuit is not valid (zeros %d, goal %d)\n", zeros_after(R), goal); return 1; }
  if (mmax > MM) mmax = MM; if (mmax < 3) mmax = 3;
  rs = mix(seed * 0x9e3779b97f4a7c15ULL + 777); if (!rs) rs = 1;
  SF.h.init(cap); SB.h.init(cap); SF.s.reserve(cap); SB.s.reserve(cap);
  auto t0 = chrono::steady_clock::now(); auto el = [&]() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  int start = (int)R.size(); delete_pass(R);
  size_t best = R.size(); write_gates(out, R);
  printf("start %d gates, after deletion pass %zu\n", start, R.size()); fflush(stdout);
  long tries = 0, plateau = 0, improved = 0, fails = 0; int sinceDel = 0;
  while (el() < tlim) {
    tries++;
    int N = (int)R.size(); int p = rnd() % N; int m = 3 + rnd() % (mmax - 2);
    static const int Dtab[MM + 1] = {0, 0, 4, 12, 12, 10, 9, 8, 7};
    int kmax = min(kcap, Dtab[m]); kmax = 2 + rnd() % (kmax - 1);
    double pa = 0.3 + 0.7 * (rnd() % 1000) / 1000.0;
    // collect the window
    u64 BT = 0, BC = 0, Qm = 0; int Q[MM], nq = 0; vector<int> I; vector<char> inwin(N, 0);
    Q[nq++] = R[p].c; Q[nq++] = R[p].t; Qm = (1ULL << R[p].c) | (1ULL << R[p].t);
    for (int i = p; i < N && (int)I.size() < kmax; i++) { int c = R[i].c, t = R[i].t;
      bool blocked = ((BC >> c) & 1) || ((BT >> t) & 1); bool cin = (Qm >> c) & 1, tin = (Qm >> t) & 1; bool inc = false;
      if (!blocked && (cin || tin)) {
        if (cin && tin) inc = true;
        else if (nq < m && (rnd() % 1000) < pa * 1000) { int w = cin ? t : c; Q[nq++] = w; Qm |= 1ULL << w; inc = true; }
      }
      if (inc) { I.push_back(i); inwin[i] = 1; } else { BT |= 1ULL << c; BC |= 1ULL << t; }
    }
    int k = (int)I.size(); if (k < 2) continue;
    u64 v[64]; for (int q = 0; q < n; q++) v[q] = cols[q]; for (int i = 0; i < p; i++) v[R[i].t] ^= v[R[i].c];
    int loc[64]; memset(loc, -1, sizeof loc); for (int i = 0; i < nq; i++) loc[Q[i]] = i;
    u64 a[MM], b[MM]; for (int i = 0; i < nq; i++) a[i] = b[i] = v[Q[i]];
    for (int i : I) b[loc[R[i].t]] ^= b[loc[R[i].c]];
    vector<Gt> seq; int sinv[MM];
    if (!resynth(nq, a, b, k, cap, seq, sinv)) { fails++; continue; }
    vector<Gt> T(R.begin(), R.begin() + p);
    for (const Gt& g : seq) T.push_back({Q[g.c], Q[g.t]});
    for (int i = p; i < N; i++) if (!inwin[i]) { int c = R[i].c, t = R[i].t; if (loc[c] >= 0) c = Q[sinv[loc[c]]]; if (loc[t] >= 0) t = Q[sinv[loc[t]]]; T.push_back({c, t}); }
    if (!valid(T)) { fprintf(stderr, "BUG: invalid circuit after move (p=%d m=%d k=%d)\n", p, nq, k); return 2; }
    bool imp = T.size() < R.size(); R.swap(T); if (imp) improved++; else plateau++;
    if (imp || ++sinceDel >= 25) { sinceDel = 0; if (delete_pass(R)) { printf("  deletion pass -> %zu\n", R.size()); fflush(stdout); } }
    if (R.size() < best) { best = R.size(); write_gates(out, R); printf("[%7.1fs] %zu gates (tries %ld plateau %ld fails %ld; window m=%d k=%d -> %zu)\n", el(), best, tries, plateau, fails, nq, k, seq.size()); fflush(stdout); }
  }
  write_gates(out, R);   // the current circuit has the best count (the walk never gets worse)
  printf("END %zu gates (start %d) tries %ld plateau %ld improved %ld fails %ld time %.1fs\n", R.size(), start, tries, plateau, improved, fails, el());
  return 0;
}

// AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
// cssprep.cpp -- reverse beam search for low-CNOT preparation circuits of CSS stabilizer states.
//
// Problem.  S = row space of an r x n binary matrix G.  The state |S> (uniform superposition over S)
// is prepared by: H on r wires, then CNOTs only.  Reverse view used here: wire q carries column v[q]
// of G (an r-bit vector); a reverse gate (c,t) does v[t] ^= v[c]; the goal is n-r zero columns.
// The gates, read in the opposite order, are the forward circuit (the r surviving wires get the H).
//
// Search.  Level-synchronous beam search over reverse gates.  A state is scored by a weight-enumerator
// potential, which is invariant under row operations and wire permutations:
//   mode 0 (exact, small r):   log sum_{c in S} x^wt(c)                         (all 2^r words)
//   mode 1 (truncated, any r): z*log(1+y) + log sum_{d in S^perp|active, wt<=wcut} y^wt(d),
//                              y=(1-x)/(1+x), z = number of zero columns.
// By the MacWilliams identity the two agree up to a constant when wcut is unbounded; for x~0.6 one has
// y~0.25, so the dual sum is dominated by low-weight words.  Words of S^perp of weight w are exactly
// the sets of w columns that sum to zero (zero column, equal pair, line, ...), and they are listed by
// a meet-in-the-middle pass over all subsets of at most ceil(L/2) active columns.
// For every state the change of the potential under each of the ~n^2 gates is obtained in one pass
// over the word list (arrays U, D below), as in the Golay-specific predecessor of this program.
// States are deduplicated by a permutation-invariant key (per-wire weight histograms of the listed words).
//
// Build: g++ -O3 -march=native -fopenmp -o build/cssprep cssprep.cpp      (add -DWIDE for r > 64)
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
#ifdef WIDE
typedef unsigned __int128 V;      // column vectors with up to 128 bits
#else
typedef u64 V;                    // column vectors with up to 64 bits
#endif
#ifndef MAXN
#define MAXN 160
#endif
static const int MAXL = 8;        // largest listed word weight in truncated mode

static int n, r;                  // wires, rank
static int mode = 0;              // 0 exact primal, 1 truncated dual
static int L = 6, wcut = 5;       // truncated mode: list words up to weight L, score words up to wcut
static int M = 100;               // candidates kept per parent
static int maxd = 0;              // optional hard depth limit (0 = off)
static double lambda_ = 0;        // optional depth penalty
static double xq = 0.6, yq;       // enumerator variables
static double a_[MAXN + 3], up_[MAXN + 3], gd_[MAXN + 3];
static double af_[MAXN + 3], upf_[MAXN + 3], gdf_[MAXN + 3];   // untruncated y^w, for the exact endgame
static int endE = 12;             // truncated mode: list all of S^perp once its dimension on the active wires is <= endE
static bool exactkey = false;
static bool tracking = false;      // truncated mode: also carry a list of seed words of S^perp (see main)

struct State { V v[MAXN]; uint8_t d[MAXN]; };
// A word on up to 192 wires (tracked seed words of S^perp).
struct Bits { u64 w[3];
  bool get(int q) const { return (w[q >> 6] >> (q & 63)) & 1; }
  void flip(int q) { w[q >> 6] ^= 1ULL << (q & 63); }
  int weight() const { return __builtin_popcountll(w[0]) + __builtin_popcountll(w[1]) + __builtin_popcountll(w[2]); }
  bool operator<(const Bits& o) const { return w[0] != o.w[0] ? w[0] < o.w[0] : w[1] != o.w[1] ? w[1] < o.w[1] : w[2] < o.w[2]; }
  bool operator==(const Bits& o) const { return w[0] == o.w[0] && w[1] == o.w[1] && w[2] == o.w[2]; } };
struct NCand { double s; uint16_t gate; };
struct Node { State s; u64 key; int zeros; int nwords; int depth; vector<NCand> c; vector<Bits> tr; };
struct Cand { double s; u32 par; uint16_t gate; };
struct Sub { V key; uint8_t idx[4]; uint8_t sz; };
struct Scratch {
  vector<double> U, D; vector<u32> hist; vector<Sub> subs; vector<NCand> tmp;
  Scratch() : U(MAXN), D((size_t)MAXN * MAXN), hist((size_t)MAXN * (MAXN + 2)) {}
};

static inline u64 mix(u64 x) { x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }
static inline u64 foldV(V x) {
#ifdef WIDE
  return mix((u64)x) ^ mix((u64)(x >> 64) + 0x9e3779b97f4a7c15ULL);
#else
  return x;
#endif
}
static u64 rngs;
static inline u64 rnd() { rngs ^= rngs << 13; rngs ^= rngs >> 7; rngs ^= rngs << 17; return rngs; }
static inline double urand() { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static inline double grand() { double u = urand() + 1e-18, v = urand(); return sqrt(-2 * log(u)) * cos(6.283185307179586 * v); }

// Hash of the code itself (reduced echelon form with pivots taken in wire order); not permutation-invariant.
static u64 canon_key(const State& s) {
  V bv[MAXN]; u64 bc[MAXN]; int nb = 0; u64 h = 1234567;
  for (int q = 0; q < n; q++) {
    V x = s.v[q]; u64 cm = 0;
    for (int k = 0; k < nb; k++) { V y = x ^ bv[k]; if (y < x) { x = y; cm ^= bc[k]; } }
    if (x) { // new pivot: keep the basis reduced so that min(x, x^b) is a valid reduction step
      u64 id = mix(0xabcdef12345ULL + nb);
      bv[nb] = x; bc[nb] = cm ^ id; nb++;
      for (int k = nb - 1; k > 0 && bv[k] > bv[k - 1]; k--) { swap(bv[k], bv[k - 1]); swap(bc[k], bc[k - 1]); }
      cm = id;
    }
    h = mix(h ^ cm) + q;
  }
  return h;
}

// Permutation-invariant key from the per-wire histograms accumulated in S.hist (row q, column w).
static u64 inv_key(const State& s, Scratch& S, int maxw, const u32* gh, int zeros) {
  u64 hs[MAXN];
  for (int q = 0; q < n; q++) {
    u64 h = 0x9e3779b97f4a7c15ULL + ((maxd || lambda_ > 0) ? s.d[q] : 0) + (s.v[q] ? 0 : 7777);
    const u32* hq = &S.hist[(size_t)q * (MAXN + 2)];
    for (int w = 1; w <= maxw; w++) h = mix(h ^ (hq[w] + 0x1234567ULL * w));
    hs[q] = h;
  }
  sort(hs, hs + n);
  u64 h = 77 + zeros; for (int q = 0; q < n; q++) h = mix(h ^ hs[q]);
  for (int w = 0; w <= maxw; w++) h = mix(h ^ gh[w]);
  return h;
}

// Fill node.c with the best M reverse gates of this state.  ctl_side: which wire indexes U (see below).
static void make_cands(Node& nd, Scratch& S, double Z, double base, bool dualconv) {
  const State& s = nd.s; int act[MAXN], m = 0, sd = 0;
  for (int q = 0; q < n; q++) { if (s.v[q]) act[m++] = q; sd += s.d[q]; }
  vector<NCand>& out = S.tmp; out.clear();
  for (int ic = 0; ic < m; ic++) { int c = act[ic];
    for (int it = 0; it < m; it++) { if (it == ic) continue; int t = act[it];
      int lo = min(c, t), hi = max(c, t);
      // exact mode: words of S containing c flip bit t.  dual mode: words of S^perp containing t flip bit c.
      double z = Z + S.U[dualconv ? t : c] + S.D[(size_t)lo * n + hi];
      if (!(z > 0)) continue;
      double sc = base + log(z);
      if (maxd || lambda_ > 0) { int l = max(s.d[c], s.d[t]) + 1; if (maxd && l > maxd) continue; sc -= lambda_ * (sd - s.d[c] - s.d[t] + 2 * l); }
      out.push_back({sc, (uint16_t)(c * n + t)});
    } }
  if ((int)out.size() > M) { nth_element(out.begin(), out.begin() + M, out.end(), [](const NCand& A, const NCand& B) { return A.s > B.s; }); out.resize(M); }
  nd.c = out;
}

static void eval_exact(Node& nd, Scratch& S) {
  const State& s = nd.s; u64 rows[64]; memset(rows, 0, sizeof rows); int zeros = 0;
  for (int q = 0; q < n; q++) { if (!s.v[q]) zeros++; for (int i = 0; i < r; i++) if ((s.v[q] >> i) & 1) rows[i] |= 1ULL << q; }
  fill(S.U.begin(), S.U.begin() + n, 0.0); fill(S.D.begin(), S.D.begin() + (size_t)n * n, 0.0);
  for (int q = 0; q < n; q++) memset(&S.hist[(size_t)q * (MAXN + 2)], 0, sizeof(u32) * (n + 2));
  u32 gh[MAXN + 2]; memset(gh, 0, sizeof gh);
  double Z = a_[0]; u64 cw = 0;
  for (u64 i = 1; i < (1ULL << r); i++) {
    cw ^= rows[__builtin_ctzll(i)]; int w = __builtin_popcountll(cw); Z += a_[w]; gh[w]++;
    double u = up_[w], g = gd_[w]; int b[64], nb = 0; u64 bb = cw; while (bb) { b[nb++] = __builtin_ctzll(bb); bb &= bb - 1; }
    for (int i1 = 0; i1 < nb; i1++) { int q = b[i1]; S.U[q] += u; S.hist[(size_t)q * (MAXN + 2) + w]++; double* Dr = &S.D[(size_t)q * n]; for (int i2 = i1 + 1; i2 < nb; i2++) Dr[b[i2]] += g; }
  }
  nd.zeros = zeros; nd.nwords = (int)min<u64>((1ULL << r) - 1, 1u << 30);
  nd.key = exactkey ? canon_key(s) : inv_key(s, S, n, gh, zeros);
  if (zeros < n - r) make_cands(nd, S, Z, 0.0, false); else nd.c.clear();
}

static void eval_trunc(Node& nd, Scratch& S) {
  const State& s = nd.s; int act[MAXN], m = 0;
  for (int q = 0; q < n; q++) if (s.v[q]) act[m++] = q;
  int zeros = n - m, hA = (L + 1) / 2, kd = (n - r) - zeros;
  bool endgame = kd <= endE && m <= 128;
  vector<Sub>& subs = S.subs; subs.clear();
  if (!endgame) {
  for (int i = 0; i < m; i++) { V k1 = s.v[act[i]]; Sub e; e.key = k1; e.idx[0] = act[i]; e.sz = 1; subs.push_back(e);
    if (hA >= 2) for (int j = i + 1; j < m; j++) { V k2 = k1 ^ s.v[act[j]]; e.key = k2; e.idx[1] = act[j]; e.sz = 2; subs.push_back(e);
      if (hA >= 3) for (int k = j + 1; k < m; k++) { V k3 = k2 ^ s.v[act[k]]; e.key = k3; e.idx[2] = act[k]; e.sz = 3; subs.push_back(e);
        if (hA >= 4) for (int l = k + 1; l < m; l++) { e.key = k3 ^ s.v[act[l]]; e.idx[3] = act[l]; e.sz = 4; subs.push_back(e); }
        e.sz = 3; }
      e.sz = 2; } }
  sort(subs.begin(), subs.end(), [](const Sub& A, const Sub& B) { return A.key < B.key; });
  }
  fill(S.U.begin(), S.U.begin() + n, 0.0); fill(S.D.begin(), S.D.begin() + (size_t)n * n, 0.0);
  int maxw = (tracking || endgame) ? n : L;
  for (int q = 0; q < n; q++) memset(&S.hist[(size_t)q * (MAXN + 2)], 0, sizeof(u32) * (maxw + 2));
  u32 gh[MAXN + 2]; memset(gh, 0, sizeof gh);
  double Z = a_[0]; int nwords = 0; size_t ns = subs.size();
  for (size_t lo = 0; lo < ns;) { size_t hi = lo + 1; while (hi < ns && subs[hi].key == subs[lo].key) hi++;
    if (hi - lo >= 2) for (size_t ia = lo; ia < hi; ia++) { const Sub& A = subs[ia]; int amax = A.idx[A.sz - 1];
      for (size_t ib = lo; ib < hi; ib++) { const Sub& B = subs[ib];
        // each dependency is emitted once, as (its lowest ceil(w/2) wires) + (the rest)
        if (B.idx[0] <= amax || (A.sz != B.sz && A.sz != B.sz + 1) || A.sz + B.sz > L) continue;
        int b[2 * 4], w = 0; for (int i = 0; i < A.sz; i++) b[w++] = A.idx[i]; for (int i = 0; i < B.sz; i++) b[w++] = B.idx[i];
        Z += a_[w]; gh[w]++; nwords++; double u = up_[w], g = gd_[w];
        for (int i1 = 0; i1 < w; i1++) { int q = b[i1]; S.U[q] += u; S.hist[(size_t)q * (MAXN + 2) + w]++; double* Dr = &S.D[(size_t)q * n]; for (int i2 = i1 + 1; i2 < w; i2++) Dr[b[i2]] += g; }
      } }
    lo = hi; }
  if (endgame) {    // few zero columns left to make: list every word of S^perp on the active wires
    typedef unsigned __int128 u128; u128 ker[64]; int nk = 0; { V bv[MAXN]; u128 bm[MAXN]; int nb = 0;
      for (int i = 0; i < m; i++) { V x = s.v[act[i]]; u128 msk = (u128)1 << i;
        for (int k = 0; k < nb; k++) { V y = x ^ bv[k]; if (y < x) { x = y; msk ^= bm[k]; } }
        if (x) { bv[nb] = x; bm[nb] = msk; nb++; for (int k = nb - 1; k > 0 && bv[k] > bv[k - 1]; k--) { swap(bv[k], bv[k - 1]); swap(bm[k], bm[k - 1]); } }
        else if (nk < 64) ker[nk++] = msk; } }
    u128 cw = 0;
    for (u64 i = 1; i < (1ULL << nk); i++) { cw ^= ker[__builtin_ctzll(i)]; int b[128], w = 0;
      u64 lo = (u64)cw, hi = (u64)(cw >> 64); while (lo) { b[w++] = act[__builtin_ctzll(lo)]; lo &= lo - 1; } while (hi) { b[w++] = act[64 + __builtin_ctzll(hi)]; hi &= hi - 1; }
      Z += af_[w]; gh[w]++; nwords++; double u = upf_[w], g = gdf_[w];
      for (int i1 = 0; i1 < w; i1++) { int q = b[i1]; S.U[q] += u; S.hist[(size_t)q * (MAXN + 2) + w]++; double* Dr = &S.D[(size_t)q * n]; for (int i2 = i1 + 1; i2 < w; i2++) Dr[b[i2]] += g; } }
  }
  if (tracking && !endgame) {   // seed words: restrict to the active wires, drop repeats, count those heavier than L
    Bits actm = {{0, 0, 0}}; for (int i = 0; i < m; i++) actm.flip(act[i]);
    vector<Bits>& tr = nd.tr; for (Bits& x : tr) { x.w[0] &= actm.w[0]; x.w[1] &= actm.w[1]; x.w[2] &= actm.w[2]; }
    sort(tr.begin(), tr.end()); tr.erase(unique(tr.begin(), tr.end()), tr.end());
    for (const Bits& x : tr) { int w = x.weight(); if (w <= L) continue;   // light words are listed above
      Z += af_[w]; gh[w]++; nwords++; double u = upf_[w], g = gdf_[w]; int b[MAXN + 32], nb = 0;
      for (int j = 0; j < 3; j++) { u64 bb = x.w[j]; while (bb) { b[nb++] = 64 * j + __builtin_ctzll(bb); bb &= bb - 1; } }
      for (int i1 = 0; i1 < nb; i1++) { int q = b[i1]; S.U[q] += u; S.hist[(size_t)q * (MAXN + 2) + w]++; double* Dr = &S.D[(size_t)q * n]; for (int i2 = i1 + 1; i2 < nb; i2++) Dr[b[i2]] += g; } }
  }
  nd.zeros = zeros; nd.nwords = nwords;
  nd.key = (exactkey || (nwords < n && !endgame)) ? (canon_key(s) ^ 0x5555) : inv_key(s, S, maxw, gh, zeros);
  if (zeros < n - r) make_cands(nd, S, Z, zeros * log1p(yq), true); else nd.c.clear();
}
static inline void eval(Node& nd, Scratch& S) {
  if (mode == 0) eval_exact(nd, S); else eval_trunc(nd, S);
  int d = 0; for (int q = 0; q < n; q++) d = max<int>(d, nd.s.d[q]); nd.depth = d;
}

int main(int argc, char** argv) {
  int W = 1000, maxg = 0, dupm = 4, seed = 1, threads = 20, automode = 1, trackcap = 0; double sigma = 0, tlimit = 1e18, over = 6;
  const char* in = nullptr; const char* out = "found.txt"; const char* seedfile = nullptr;
  for (int i = 1; i < argc; i++) { string k = argv[i]; auto nx = [&]() { return argv[++i]; };
    if (k == "-in") in = nx(); else if (k == "-out") out = nx(); else if (k == "-W") W = atoi(nx()); else if (k == "-M") M = atoi(nx());
    else if (k == "-x") xq = atof(nx()); else if (k == "-mode") { mode = atoi(nx()); automode = 0; } else if (k == "-L") L = atoi(nx());
    else if (k == "-seed") seed = atoi(nx()); else if (k == "-sigma") sigma = atof(nx()); else if (k == "-dup") dupm = atoi(nx());
    else if (k == "-maxg") maxg = atoi(nx()); else if (k == "-maxd") maxd = atoi(nx()); else if (k == "-lambda") lambda_ = atof(nx());
    else if (k == "-threads") threads = atoi(nx()); else if (k == "-time") tlimit = atof(nx()); else if (k == "-over") over = atof(nx());
    else if (k == "-exactkey") exactkey = true; else if (k == "-track") trackcap = atoi(nx()); else if (k == "-E") endE = atoi(nx()); else if (k == "-seedfile") seedfile = nx(); else { fprintf(stderr, "unknown option %s\n", k.c_str()); return 1; } }
  if (!in) { fprintf(stderr, "usage: cssprep -in gen.txt [-out f] [-W beam] [-x 0.6] [-mode 0|1] [-L 6] ...\n"); return 1; }
  FILE* f = fopen(in, "r"); if (!f || fscanf(f, "%d %d", &n, &r) != 2) { fprintf(stderr, "cannot read %s\n", in); return 1; }
  if (n > MAXN || r > (int)sizeof(V) * 8) { fprintf(stderr, "n or r too large for this build\n"); return 1; }
  Node root; memset(&root.s, 0, sizeof(State));
  for (int i = 0; i < r; i++) { char buf[4096]; if (fscanf(f, "%4000s", buf) != 1 || (int)strlen(buf) != n) { fprintf(stderr, "bad row %d\n", i); return 1; }
    for (int q = 0; q < n; q++) if (buf[q] == '1') root.s.v[q] |= (V)1 << i; }
  fclose(f);
  if (maxg <= 0) maxg = 6 * n;   // give up on runs that wander
  if (automode) mode = (r <= 16 && n <= 64) ? 0 : 1;
  if (mode == 0 && (n > 64 || r > 26)) { fprintf(stderr, "exact mode needs n<=64, r<=26\n"); return 1; }
  if (L > MAXL) L = MAXL; if (L < 2) L = 2; wcut = L - 1;
  yq = (1 - xq) / (1 + xq);
  // Optional seed list (truncated mode, n <= 64, small dual): all words of S^perp up to a weight chosen so
  // that at most trackcap words are kept.  They are carried through the gates (a word containing t gets
  // bit c flipped) and give the potential a long-range part when S^perp has no words of weight <= L.
  if (mode == 1 && trackcap > 0 && n <= 64 && n - r <= 30) {
    vector<u64> ker; { V bv[MAXN]; u64 bm[MAXN]; int nb = 0;
      for (int q = 0; q < n; q++) { V x = root.s.v[q]; u64 msk = 1ULL << q;
        for (int k = 0; k < nb; k++) { V y = x ^ bv[k]; if (y < x) { x = y; msk ^= bm[k]; } }
        if (x) { bv[nb] = x; bm[nb] = msk; nb++; for (int k = nb - 1; k > 0 && bv[k] > bv[k - 1]; k--) { swap(bv[k], bv[k - 1]); swap(bm[k], bm[k - 1]); } }
        else ker.push_back(msk); } }
    int kd = ker.size(); vector<u64> cnt(n + 1, 0); u64 cw = 0;
    for (u64 i = 1; i < (1ULL << kd); i++) { cw ^= ker[__builtin_ctzll(i)]; cnt[__builtin_popcountll(cw)]++; }
    int seedw = 0; u64 cum = 0; for (int w = 1; w <= n; w++) { if (!cnt[w]) continue; if (cum && cum + cnt[w] > (u64)trackcap) break; cum += cnt[w]; seedw = w; if (cum > (u64)trackcap) break; }
    cw = 0; for (u64 i = 1; i < (1ULL << kd); i++) { cw ^= ker[__builtin_ctzll(i)]; if (__builtin_popcountll(cw) <= seedw) root.tr.push_back(Bits{{cw, 0, 0}}); }
    tracking = true; printf("tracking %zu seed words of weight <= %d\n", root.tr.size(), seedw);
  }
  if (mode == 1 && seedfile) {   // seed words supplied by the caller (they must lie in S^perp), one bitstring per line
    FILE* sf = fopen(seedfile, "r"); char buf[4096]; if (!sf) { fprintf(stderr, "cannot read %s\n", seedfile); return 1; }
    while (fscanf(sf, "%4000s", buf) == 1) { if ((int)strlen(buf) != n) continue; Bits x = {{0, 0, 0}}; V acc = 0;
      for (int q = 0; q < n; q++) if (buf[q] == '1') { x.flip(q); acc ^= root.s.v[q]; }
      if (acc) { fprintf(stderr, "seed word is not orthogonal to S\n"); return 1; }
      root.tr.push_back(x); }
    fclose(sf); tracking = true; printf("tracking %zu seed words from file\n", root.tr.size());
  }
  if (mode == 0) { for (int w = 0; w <= n + 2; w++) a_[w] = pow(xq, w); }
  else { for (int w = 0; w <= MAXN + 2; w++) a_[w] = (w <= wcut || tracking) ? pow(yq, w) : 0.0; }
  for (int w = 0; w <= n + 1; w++) { up_[w] = a_[w + 1] - a_[w]; gd_[w] = (w ? a_[w - 1] - a_[w] : 0) - up_[w]; }
  for (int w = 0; w <= MAXN + 2; w++) af_[w] = pow(yq, w);
  for (int w = 0; w <= n + 1; w++) { upf_[w] = af_[w + 1] - af_[w]; gdf_[w] = (w ? af_[w - 1] - af_[w] : 0) - upf_[w]; }
  rngs = mix(seed * 0x9e3779b97f4a7c15ULL + 12345); if (!rngs) rngs = 1;
  omp_set_num_threads(threads);
  vector<Scratch> SC(threads);
  double t0 = omp_get_wtime();
  eval(root, SC[0]);
  printf("n=%d r=%d mode=%d L=%d x=%.3f y=%.3f W=%d M=%d seed=%d sigma=%.3f root: zeros=%d words=%d\n", n, r, mode, L, xq, yq, W, M, seed, sigma, root.zeros, root.nwords); fflush(stdout);
  vector<Node> cur; cur.push_back(root);
  vector<vector<u32>> PAR; vector<vector<uint16_t>> GATE;
  unordered_set<u64> gseen; gseen.insert(root.key);
  vector<Cand> cands; int goal = n - r;
  if (root.zeros == goal) { FILE* g = fopen(out, "w"); fclose(g); printf("FOUND 0 gates depth 0 -> %s\n", out); return 0; }
  for (int lev = 1; lev <= maxg; lev++) {
    cands.clear();
    for (u32 p = 0; p < cur.size(); p++) for (const NCand& c : cur[p].c) cands.push_back({c.s + (sigma > 0 ? sigma * grand() : 0), p, c.gate});
    if (cands.empty()) { printf("lev %d: beam died\n", lev); return 3; }
    sort(cands.begin(), cands.end(), [](const Cand& A, const Cand& B) { return A.s > B.s; });
    vector<Node> nxt; nxt.reserve(W); vector<u32> par; vector<uint16_t> gt; unordered_map<u64, int> fp;
    size_t pos = 0, walked = 0, maxwalk = (size_t)(over * W) + 64; int bestz = 0, nterm = 0, found = -1, founddepth = 1 << 30; u32 fpar = 0; uint16_t fgate = 0; double bests = -1e300;
    vector<Node> chunk; vector<u32> cidx;
    while ((int)nxt.size() < W && pos < cands.size() && walked < maxwalk) {
      cidx.clear(); size_t want = min<size_t>(max<size_t>(64, (W - nxt.size()) * 5 / 4 + 16), maxwalk - walked);
      while (cidx.size() < want && pos < cands.size()) { const Cand& cd = cands[pos];
        if (sigma <= 0) { u64 fk; memcpy(&fk, &cd.s, 8); int& cnt = fp[mix(fk >> 10)]; if (cnt >= dupm) { pos++; continue; } cnt++; }
        cidx.push_back((u32)pos); pos++; }
      chunk.resize(cidx.size()); walked += cidx.size();
      #pragma omp parallel for schedule(dynamic, 4)
      for (size_t i = 0; i < cidx.size(); i++) { const Cand& cd = cands[cidx[i]]; Node& nd = chunk[i]; nd.s = cur[cd.par].s;
        int c = cd.gate / n, t = cd.gate % n; nd.s.v[t] ^= nd.s.v[c];
        if (tracking) { nd.tr = cur[cd.par].tr; for (Bits& x : nd.tr) if (x.get(t)) x.flip(c); } int l = max(nd.s.d[c], nd.s.d[t]) + 1; nd.s.d[c] = nd.s.d[t] = (uint8_t)min(l, 255);
        eval(nd, SC[omp_get_thread_num()]); }
      for (size_t i = 0; i < cidx.size(); i++) { Node& nd = chunk[i]; const Cand& cd = cands[cidx[i]];
        bool term = nd.zeros == goal;
        if (term) { nterm++; if (nd.depth < founddepth) { founddepth = nd.depth; fpar = cd.par; fgate = cd.gate; } continue; }   // keep the shallowest terminal state
        if ((int)nxt.size() >= W) continue;
        if (!gseen.insert(nd.key).second) continue;
        if (nd.zeros > bestz) bestz = nd.zeros; if (cd.s > bests) bests = cd.s;
        nxt.push_back(std::move(nd)); par.push_back(cd.par); gt.push_back(cd.gate); }
      if (nterm > 0 && walked >= (size_t)min(W, 2000)) break;
    }
    if (nterm > 0) { par.push_back(fpar); gt.push_back(fgate); found = (int)par.size() - 1; }
    PAR.push_back(par); GATE.push_back(gt); cur.swap(nxt);
    double el = omp_get_wtime() - t0;
    printf("lev %3d beam %zu cands %zu walked %zu bestzeros %d/%d nterm %d bestscore %.4f t=%.1fs\n", lev, cur.size(), cands.size(), walked, max(bestz, found >= 0 ? goal : 0), goal, nterm, bests, el); fflush(stdout);
    if (found >= 0) {
      vector<int> g; u32 idx = found; for (int l = lev - 1; l >= 0; l--) { g.push_back(GATE[l][idx]); idx = PAR[l][idx]; }
      FILE* fo = fopen(out, "w"); for (int gg : g) fprintf(fo, "%d %d\n", gg / n, gg % n); fclose(fo);   // forward order
      printf("FOUND %d gates depth %d -> %s (%.1fs)\n", lev, founddepth, out, el); return 0; }
    if (cur.empty()) { printf("lev %d: beam died\n", lev); return 3; }
    if (el > tlimit) { printf("time limit\n"); return 2; }
  }
  printf("gate limit\n"); return 2;
}

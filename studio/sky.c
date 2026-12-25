// Небо с облаками и Арарат. gcc -O3 -march=native -ffast-math -fopenmp sky.c -o sky -lm
// sky ararat <файл> <азимут солнца> <высота солнца> <вечер 0..1>   — гора с прозрачным фоном
// sky sky <файл> <азимут> <высота> <вечер> <облачность>             — небо
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } V;
static V v(float x, float y, float z) { return (V){x, y, z}; }
static V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static V mul(V a, float k) { return v(a.x * k, a.y * k, a.z * k); }
static V had(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V norm(V a) { return mul(a, 1 / sqrtf(dot(a, a) + 1e-12f)); }
static V mix(V a, V b, float t) { return add(mul(a, 1 - t), mul(b, t)); }
static float clamp(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static float step_(float a, float b, float x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }

static uint32_t h3(int x, int y, int z) {
  uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u;
  h = (h ^ (h >> 13)) * 1274126177u;
  return h ^ (h >> 16);
}
static float hf(int x, int y, int z) { return (h3(x, y, z) & 0xffffff) / 16777215.0f; }
static float noise(float x, float y, float z) {
  int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z);
  float a = x - i, b = y - j, c = z - k;
  a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c);
#define L(p, q, t) ((p) + ((q) - (p)) * (t))
  return L(L(L(hf(i, j, k), hf(i + 1, j, k), a), L(hf(i, j + 1, k), hf(i + 1, j + 1, k), a), b),
           L(L(hf(i, j, k + 1), hf(i + 1, j, k + 1), a), L(hf(i, j + 1, k + 1), hf(i + 1, j + 1, k + 1), a), b), c);
}
static float fbm(float x, float y, float z, int n) {
  float s = 0, a = 0.5f, t = 0;
  for (int i = 0; i < n; i++) { s += a * noise(x, y, z); t += a; a *= 0.5f; x = x * 2.03f + 17; y = y * 2.03f + 31; z = z * 2.03f + 7; }
  return s / t;
}

// ---------- рельеф ----------
enum { N = 1400 };
static const float SIZE = 46; // км
static float H[N][N];

static float ridge(float x, float y, int n) {
  float s = 0, a = 0.5f, t = 0;
  for (int i = 0; i < n; i++) { float r = 1 - fabsf(2 * noise(x, y, 5) - 1); s += a * r * r; t += a; a *= 0.5f; x = x * 2.1f + 9; y = y * 2.1f + 3; }
  return s / t;
}

static void terrain(void) {
#pragma omp parallel for
  for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) {
    float x = (i / (float)N - 0.5f) * SIZE, y = (j / (float)N - 0.5f) * SIZE; // y растёт к зрителю
    float wx = x + 1.5f * (fbm(x * 0.35f, y * 0.35f, 1, 4) - 0.5f), wy = y + 1.5f * (fbm(x * 0.35f, y * 0.35f, 9, 4) - 0.5f);
    float mx = wx - 4.5f, my = wy, r = sqrtf(mx * mx * 0.86f + my * my);
    float big = 4.35f * expf(-powf(r / 6.1f, 1.22f)); // округлая вершина
    if (big < 0) big = 0;
    // западное плечо Масиса
    float sx = wx - 8.8f, sy = wy - 0.6f;
    big = fmaxf(big, 2.05f * expf(-powf(sqrtf(sx * sx * 0.7f + sy * sy) / 4.4f, 1.2f)));
    float lx = wx + 7.4f, ly = wy - 1.2f, q = sqrtf(lx * lx + ly * ly);
    float small = 2.95f * expf(-powf(q / 3.75f, 1.14f));
    float h = log1pf(expf(big * 5) - 1 + expf(small * 5) - 1) / 5;
    // Ахурийское ущелье смотрит на Ереван
    float a = mx + 1.1f + 0.18f * my, cut = expf(-a * a / 0.35f) * step_(0.6f, 2.0f, my) * (1 - step_(4.5f, 8.5f, my));
    h -= 0.62f * cut * step_(0.3f, 2.0f, h);
    float rough = 0.12f + 0.3f * step_(0.3f, 2.6f, h);
    h += rough * (ridge(x * 0.55f, y * 0.55f, 6) - 0.45f) + 0.10f * (fbm(x * 1.4f, y * 1.4f, 3, 5) - 0.5f) * step_(0.1f, 1.0f, h);
    H[j][i] = h;
  }
}

static uint32_t seed = 12345;
static float rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return (seed & 0xffffff) / 16777216.0f; }
static float sample(float x, float y, float *gx, float *gy) {
  int i = (int)x, j = (int)y; float a = x - i, b = y - j;
  float p = H[j][i], q = H[j][i + 1], r = H[j + 1][i], s = H[j + 1][i + 1];
  *gx = (q - p) * (1 - b) + (s - r) * b; *gy = (r - p) * (1 - a) + (s - q) * a;
  return p * (1 - a) * (1 - b) + q * a * (1 - b) + r * (1 - a) * b + s * a * b;
}
static void deposit(float x, float y, float k) {
  int i = (int)x, j = (int)y; float a = x - i, b = y - j;
  H[j][i] += k * (1 - a) * (1 - b); H[j][i + 1] += k * a * (1 - b); H[j + 1][i] += k * (1 - a) * b; H[j + 1][i + 1] += k * a * b;
}
static void erode(int drops) { // капли воды размывают склоны
  const float cell = SIZE / N;
  for (int d = 0; d < drops; d++) {
    float x = 2 + rnd() * (N - 5), y = 2 + rnd() * (N - 5), dx = 0, dy = 0, speed = 1, water = 1, load = 0;
    for (int s = 0; s < 70; s++) {
      float gx, gy, h = sample(x, y, &gx, &gy);
      dx = dx * 0.25f - gx * 0.75f; dy = dy * 0.25f - gy * 0.75f;
      float l = sqrtf(dx * dx + dy * dy); if (l < 1e-9f) break;
      dx /= l; dy /= l;
      float nx = x + dx, ny = y + dy; if (nx < 2 || ny < 2 || nx > N - 3 || ny > N - 3) break;
      float ax, ay, drop = sample(nx, ny, &ax, &ay) - h;
      float can = fmaxf(-drop, 0.0004f) * speed * water * 5;
      if (load > can || drop > 0) { float put = drop > 0 ? fminf(drop, load) : (load - can) * 0.25f; load -= put; deposit(x, y, put); }
      else { float take = fminf((can - load) * 0.22f, -drop); load += take; deposit(x, y, -take); }
      speed = sqrtf(fmaxf(0, speed * speed - drop / cell * 3)); water *= 0.985f; x = nx; y = ny;
    }
  }
}
static float height(float x, float y) { // км
  float i = (x / SIZE + 0.5f) * N, j = (y / SIZE + 0.5f) * N;
  if (i < 1 || j < 1 || i > N - 3 || j > N - 3) return 0;
  float a, b; return sample(i, j, &a, &b);
}

static void save(const char *path, const float *data, int w, int h, int channels) {
  FILE *f = fopen(path, "wb"); int head[3] = {w, h, channels};
  fwrite(head, 4, 3, f); fwrite(data, 4, (size_t)w * h * channels, f); fclose(f);
}

static void ararat(const char *path, V sun, float dusk) {
  terrain(); erode(900000);
  const int W = 3072, HH = 900, S = 2;
  float *out = calloc((size_t)W * HH * 4, 4);
  V light = mix(v(1.0f, 0.95f, 0.88f), v(1.0f, 0.62f, 0.42f), dusk), shade = mix(v(0.30f, 0.39f, 0.53f), v(0.36f, 0.33f, 0.46f), dusk);
  V hazy = mix(v(0.62f, 0.78f, 0.95f), v(0.92f, 0.66f, 0.52f), dusk);
#pragma omp parallel for schedule(dynamic, 8)
  for (int px = 0; px < W; px++) for (int s0 = 0; s0 < S; s0++) {
    float az = ((px + (s0 + 0.5f) / S) / W - 0.5f) * 0.62f; // рад
    float t = 34; // км от зрителя до начала рельефа
    for (int py = HH - 1; py >= 0; py--) for (int s1 = 0; s1 < S; s1++) {
      float el = ((HH - 1 - py + (s1 + 0.5f) / S) / HH) * 0.108f - 0.012f;
      float cx = sinf(az), cy = cosf(az), hit = 0, x = 0, y = 0;
      for (; t < 80; t += 0.018f) {
        x = cx * t; y = 57 - cy * t;
        if (height(x, y) + 0.0f > 0.12f + el * t) { hit = 1; break; }
      }
      if (!hit) break;
      const float e = 0.035f;
      float hh = height(x, y);
      V n = norm(v(height(x - e, y) - height(x + e, y), 2 * e, height(x, y - e) - height(x, y + e)));
      float lit = fmaxf(0, dot(n, sun)), dark = 1;
      if (lit > 0) for (float k = 0.05f; k < 9; k *= 1.16f) { float g = hh + 0.01f + sun.y * k - height(x + sun.x * k, y + sun.z * k); dark = fminf(dark, clamp(0.5f + g / (0.05f * k), 0, 1)); if (dark <= 0) break; }
      float slope = n.y, tex = fbm(x * 9, y * 9, hh * 9, 4), patch = fbm(x * 2.2f, y * 2.2f, 4, 5);
      float line = 1.62f + 0.75f * (patch - 0.5f) + 0.5f * (tex - 0.5f) - 0.35f * (n.z > 0 ? n.z : 0);
      if (x < -1.5f) line += 0.62f;
      float snow = step_(line - 0.12f, line + 0.25f, hh) * step_(0.34f + 0.22f * tex, 0.62f + 0.18f * tex, slope + 0.10f * (hh - 2.4f));
      V rock = mix(v(0.13f, 0.11f, 0.105f), v(0.27f, 0.22f, 0.19f), tex);
      V low = mix(v(0.24f, 0.21f, 0.14f), v(0.33f, 0.28f, 0.19f), patch);
      V base = mix(low, rock, step_(0.5f, 1.5f, hh));
      base = mix(base, v(0.90f, 0.92f, 0.95f), snow);
      float up = 0.5f + 0.5f * slope;
      V c = had(base, add(mul(light, 2.1f * lit * dark), mul(shade, 0.85f * up)));
      float far = (1 - expf(-0.016f * (t - 20))) * expf(-hh * 0.42f), air = clamp(0.10f + 0.62f * far, 0, 0.94f);
      air = clamp(air + 0.55f * expf(-hh * 2.2f), 0, 0.985f);
      c = mix(c, hazy, air);
      float *o = out + ((size_t)py * W + px) * 4;
      o[0] += c.x / (S * S); o[1] += c.y / (S * S); o[2] += c.z / (S * S); o[3] += 1.0f / (S * S);
    }
  }
  save(path, out, W, HH, 4);
}

// ---------- небо ----------
static V air(V d, V sun, float dusk) { // рассеяние Рэлея и Ми, одно отражение
  const float R = 6360, T = 6420; V o = v(0, R + 1.0f, 0);
  const V br = {5.8e-3f, 13.5e-3f, 33.1e-3f}; const float bm = 6e-3f;
  d.y = 0.035f + fmaxf(0, d.y) * 0.965f;
  d = norm(d);
  float b = dot(o, d), t = -b + sqrtf(b * b - dot(o, o) + T * T), dt = t / 20, mu = dot(d, sun), or_ = 0, om = 0;
  V sr = v(0, 0, 0), sm = v(0, 0, 0);
  for (int i = 0; i < 20; i++) {
    V p = add(o, mul(d, (i + 0.5f) * dt)); float h = sqrtf(dot(p, p)) - R, hr = expf(-h / 8) * dt, hm = expf(-h / 1.2f) * dt;
    or_ += hr; om += hm;
    float b2 = dot(p, sun), t2 = -b2 + sqrtf(fmaxf(0, b2 * b2 - dot(p, p) + T * T)), l = t2 / 8, lr = 0, lm = 0;
    for (int k = 0; k < 8; k++) { V q = add(p, mul(sun, (k + 0.5f) * l)); float g = sqrtf(dot(q, q)) - R; if (g < 0) g = 0; lr += expf(-g / 8) * l; lm += expf(-g / 1.2f) * l; }
    V tau = add(mul(br, or_ + lr), mul(v(1, 1, 1), bm * 1.1f * (om + lm)));
    V a = v(expf(-tau.x), expf(-tau.y), expf(-tau.z));
    sr = add(sr, mul(a, hr)); sm = add(sm, mul(a, hm));
  }
  float pr = 3 / (16 * M_PI) * (1 + mu * mu), g = 0.76f, pm = 3 / (8 * M_PI) * ((1 - g * g) * (1 + mu * mu)) / ((2 + g * g) * powf(1 + g * g - 2 * g * mu, 1.5f));
  V c = add(mul(had(sr, br), pr * 20), mul(sm, pm * bm * 20));
  return add(c, mul(v(0.03f, 0.045f, 0.075f), 1 - 0.5f * dusk)); // многократное рассеяние
}

static float cover = 0.5f;
static float cloud(V p, int fine) {
  float low = 1.9f, high = 3.3f, k = (p.y - low) / (high - low);
  if (k <= 0 || k >= 1) return 0;
  float shape = fbm(p.x * 0.30f + 3, p.y * 0.42f, p.z * 0.30f, fine ? 4 : 3), area = fbm(p.x * 0.075f + 40, 2, p.z * 0.075f, 2);
  float c = shape - (1.02f - 0.62f * cover * (0.45f + area)) - 0.35f * k * k + 0.05f;
  if (c < -0.12f) return 0;
  if (fine) c -= 0.24f * (1 - fbm(p.x * 2.1f, p.y * 2.1f, p.z * 2.1f, 4)) * (1 - 0.4f * k);
  return clamp(c * 5.5f, 0, 1) * step_(0, 0.12f, k);
}

static void sky(const char *path, V sun, float dusk) {
  const int W = 2048, HH = 900;
  float *out = calloc((size_t)W * HH * 3, 4);
  V light = mul(mix(v(1.0f, 0.95f, 0.87f), v(1.0f, 0.60f, 0.36f), dusk), 5.0f), amb = mix(v(0.55f, 0.66f, 0.82f), v(0.60f, 0.50f, 0.60f), dusk);
#pragma omp parallel for schedule(dynamic, 4)
  for (int py = 0; py < HH; py++) for (int px = 0; px < W; px++) {
    float az = ((px + 0.5f) / W - 0.5f) * 2.62f, el = (1 - (py + 0.5f) / HH) * 1.15f - 0.05f;
    V d = v(sinf(az) * cosf(el), sinf(el), -cosf(az) * cosf(el));
    V c = air(d, sun, dusk), back = c;
    float mu = dot(d, sun);
    c = add(c, mul(mix(v(1, 0.93f, 0.8f), v(1, 0.6f, 0.3f), dusk), 0.5f * powf(fmaxf(mu, 0), 350) + 40 * step_(0.99990f, 0.99996f, mu)));
    if (d.y > 0.02f) {
      float a = 1.9f / d.y, b = 3.3f / d.y;  if (b > 60) b = 60;
      float through = 1; V sum = v(0, 0, 0); int steps = 56; float dt = (b - a) / steps;
      float t = a + dt * hf(px, py, 77);
      if (a < 60) for (int i = 0; i < steps && through > 0.02f; i++, t += dt) {
        V p = mul(d, t); float den = cloud(p, 1); if (den <= 0) continue;
        float thick = 0; for (int k = 1; k <= 5; k++) thick += cloud(add(p, mul(sun, 0.09f * k * k)), 0) * 0.09f * (2 * k - 1);
        float beer = expf(-7 * thick) * 0.8f + 0.2f * expf(-1.6f * thick), hg = 0.22f + 0.5f * powf(fmaxf(mu, 0), 6);
        float k = (p.y - 1.9f) / 1.4f, ext = expf(-den * dt * 9);
        V l = add(mul(light, beer * hg), mul(amb, 0.42f + 0.62f * k));
        float far = 1 - expf(-t * 0.035f); l = mix(l, mul(back, 1.12f), far);
        sum = add(sum, mul(l, through * (1 - ext))); through *= ext;
      }
      c = add(mul(c, through), sum);
    }
    float *o = out + ((size_t)py * W + px) * 3; o[0] = c.x; o[1] = c.y; o[2] = c.z;
  }
  save(path, out, W, HH, 3);
}

int main(int n, char **a) {
  float az = atof(a[3]) * M_PI / 180, el = atof(a[4]) * M_PI / 180, dusk = atof(a[5]);
  V sun = v(sinf(az) * cosf(el), sinf(el), -cosf(az) * cosf(el)); // игра: вперёд −z, вправо +x
  if (!strcmp(a[1], "ararat")) ararat(a[2], sun, dusk);
  else { cover = atof(a[6]); sky(a[2], sun, dusk); }
  return 0;
}

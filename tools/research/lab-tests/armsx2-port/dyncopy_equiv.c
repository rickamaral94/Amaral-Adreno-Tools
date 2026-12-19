#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "vk_graphics_state.h"

void old_copy(struct vk_dynamic_graphics_state *dst, const struct vk_dynamic_graphics_state *src);
void new_copy(struct vk_dynamic_graphics_state *dst, const struct vk_dynamic_graphics_state *src);

static uint64_t rng = 0x9e3779b97f4a7c15ull;
static uint32_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (uint32_t)rng; }

/* Random bytes from a tiny alphabet so equal groups are common; sometimes a NaN
 * or -0.0 written over a float-aligned word. */
static void fill(void *p, size_t n)
{
   uint8_t *b = p;
   for (size_t i = 0; i < n; i++) b[i] = (rnd() % 4 == 0) ? (rnd() & 3) : 0;
   for (size_t i = 0; i + 4 <= n; i += 4) {
      uint32_t r = rnd() % 64;
      if (r == 0) { float f = NAN; memcpy(b + i, &f, 4); }
      else if (r == 1) { float f = -0.0f; memcpy(b + i, &f, 4); }
      else if (r == 2) { float f = 1.0f; memcpy(b + i, &f, 4); }
   }
}

/* Perturb a few random bytes of dst so it is near src. */
static void perturb(uint8_t *d, size_t n, int k)
{
   for (int i = 0; i < k; i++) d[rnd() % n] ^= (uint8_t)(1u << (rnd() % 8));
}

int main(int argc, char **argv)
{
   long iters = argc > 1 ? atol(argv[1]) : 2000000;
   static struct vk_dynamic_graphics_state src, d0, d1, d2;
   static struct vk_vertex_input_state vsrc, v1, v2;
   static struct vk_sample_locations_state ssrc, s1, s2;
   long mismatches = 0, skipped_groups_equal = 0;
   const size_t off_vi = offsetof(struct vk_dynamic_graphics_state, vi);
   const size_t off_sl = offsetof(struct vk_dynamic_graphics_state, ms.sample_locations);

   for (long it = 0; it < iters; it++) {
      fill(&src, sizeof(src));
      fill(&vsrc, sizeof(vsrc));
      fill(&ssrc, sizeof(ssrc));
      int mode = rnd() % 4;
      if (mode == 0) fill(&d0, sizeof(d0));
      else { d0 = src; perturb((uint8_t *)&d0, sizeof(d0), mode == 1 ? 0 : (mode == 2 ? 2 : 40)); }
      if (mode == 1) skipped_groups_equal++;
      /* Copies of the same starting dst for both functions. */
      d1 = d0; d2 = d0;
      fill(&v1, sizeof(v1)); v2 = v1;
      fill(&s1, sizeof(s1)); s2 = s1;
      src.vi = &vsrc; src.ms.sample_locations = &ssrc;
      d1.vi = &v1; d1.ms.sample_locations = &s1;
      d2.vi = &v2; d2.ms.sample_locations = &s2;
      /* Bound array counts so COPY_ARRAY stays in range. */
      src.vp.viewport_count %= MESA_VK_MAX_VIEWPORTS + 1;
      src.vp.scissor_count %= MESA_VK_MAX_SCISSORS + 1;
      src.dr.rectangle_count %= MESA_VK_MAX_DISCARD_RECTANGLES + 1;
      src.cb.attachment_count %= MESA_VK_MAX_COLOR_ATTACHMENTS + 1;
      d1.vp.viewport_count = d2.vp.viewport_count = d0.vp.viewport_count % (MESA_VK_MAX_VIEWPORTS + 1);
      d1.vp.scissor_count = d2.vp.scissor_count = d0.vp.scissor_count % (MESA_VK_MAX_SCISSORS + 1);
      d1.dr.rectangle_count = d2.dr.rectangle_count = d0.dr.rectangle_count % (MESA_VK_MAX_DISCARD_RECTANGLES + 1);
      ssrc.per_pixel = (ssrc.per_pixel % 64) ? VK_SAMPLE_COUNT_1_BIT : VK_SAMPLE_COUNT_4_BIT;
      s1.per_pixel = s2.per_pixel = VK_SAMPLE_COUNT_4_BIT;
      ssrc.grid_size.width = ssrc.grid_size.height = 1;
      
      vsrc.attributes_valid &= (1ull << MESA_VK_MAX_VERTEX_ATTRIBUTES) - 1;

      if (BITSET_TEST(src.set, MESA_VK_DYNAMIC_VP_VIEWPORTS)) BITSET_SET(src.set, MESA_VK_DYNAMIC_VP_VIEWPORT_COUNT);
      if (BITSET_TEST(src.set, MESA_VK_DYNAMIC_VP_SCISSORS)) BITSET_SET(src.set, MESA_VK_DYNAMIC_VP_SCISSOR_COUNT);
      if (BITSET_TEST(src.set, MESA_VK_DYNAMIC_VI_BINDING_STRIDES)) BITSET_SET(src.set, MESA_VK_DYNAMIC_VI_BINDINGS_VALID);
      old_copy(&d1, &src);
      new_copy(&d2, &src);

      uint8_t *a = (uint8_t *)&d1, *b = (uint8_t *)&d2;
      int bad = 0;
      for (size_t i = 0; i < sizeof(d1); i++) {
         if ((i >= off_vi && i < off_vi + sizeof(void *)) ||
             (i >= off_sl && i < off_sl + sizeof(void *)))
            continue;
         if (a[i] != b[i]) { bad = 1; if (mismatches < 5) fprintf(stderr, "it %ld: dst byte %zu differs\n", it, i); break; }
      }
      if (memcmp(&v1, &v2, sizeof(v1)) || memcmp(&s1, &s2, sizeof(s1))) bad = 1;
      mismatches += bad;
   }
   printf("iterations=%ld identical-src-start=%ld mismatches=%ld\n", iters, skipped_groups_equal, mismatches);
   return mismatches != 0;
}

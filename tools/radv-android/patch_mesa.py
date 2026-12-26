#!/usr/bin/env python3
"""Patch Mesa's RADV source for GBOS Android. Run from the Mesa source root; idempotent.

One patch for amd driver:
RADV's own vkGetAndroidHardwareBufferPropertiesANDROID returns format UNDEFINED / externalFormat 0 for YV12, so Skia fails. Renaming RADV entrypoint allows weak entrypoint to resolve NULL, so dispatch falls back to vk_common_GetAndroidHardwareBufferPropertiesANDROID, mapping DRM_FORMAT_YVU420 to VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM.
Note fallback only works when gralloc fourcc is DRM_FORMAT_YVU420; unverified runtime.
TMZ patch removed because Stoney GFX8 radv_tmz_enabled() already false; requires GFX10+ or Vega10.
"""
import sys

P = 'src/amd/vulkan/radv_android.c'
OLD = 'VkResult\nradv_GetAndroidHardwareBufferPropertiesANDROID('
NEW = 'static VkResult __attribute__((unused))\ngbos_unused_radv_GetAndroidHardwareBufferPropertiesANDROID(')


def patch_once(path, old, new):
    with open(path) as f:
        source = f.read()
    if new in source:
        print('already patched:', path)
        return
    count = source.count(old)
    if count != 1:
        sys.exit(f'{path}: anchor found {count} times (expected 1); nothing written')
    with open(path, 'w') as f:
        f.write(source.replace(old, new))
    print('patched:', path)


def main():
    driver = sys.argv[1] if len(sys.argv) > 1 else 'amd'
    if driver != 'amd':
        print('no patches for', driver)
        return
    patch_once(P, OLD, NEW)


if __name__ == '__main__':
    main()

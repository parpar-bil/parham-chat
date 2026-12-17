
[app]

title = PARHAM CHAT
package.name = parhamchat
package.domain = org.parhamchat

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf,otf

version = 1.0.0

requirements = python3,kivy,requests,websocket-client,arabic-reshaper,python-bidi,pillow,charset-normalizer==2.1.1

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO

android.api = 36
android.minapi = 24
android.ndk = 29
android.ndk_api = 24
android.archs = arm64-v8a

android.accept_sdk_license = True

p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 0



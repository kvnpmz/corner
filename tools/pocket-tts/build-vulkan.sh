#!/bin/sh
# Build with the same Pocket and ggml revisions as the validated English pack.
set -eu
if [ "$#" -lt 2 ]; then echo "usage: build-vulkan.sh POCKET_SOURCE BUILD_DIR [CMAKE_FLAGS...]" >&2; exit 2; fi
here=$(cd "$(dirname "$0")" && pwd)
src=$(cd "$1" && pwd)
mkdir -p "$2"
build=$(cd "$2" && pwd)
shift 2
check_source() {
    if [ "$(git -C "$1" rev-parse HEAD)" != "$2" ] || ! git -C "$1" diff --quiet HEAD --; then
        echo "Expected a clean checkout of $2 at $1" >&2
        exit 1
    fi
}
check_source "$src" 0faec4668fb40dc363685d75343d5f9f5f08c978
check_source "$src/ggml" 9b044a1dabb929ba14444fab3fdff5ddebe067ee

cmake -G Ninja -S "$src" -B "$build" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON "$@" \
    -DBUILD_SHARED_LIBS=OFF -DGGML_OPENMP=OFF -DGGML_CPU=OFF -DGGML_VULKAN=ON
cmake --build "$build" -j 4 --target pocket-core ggml-vulkan yyjson
cd "$build"
vulkan=$(awk -F= '/^Vulkan_LIBRARY:[^=]*=/{print $2}' CMakeCache.txt)
c++ -O3 -DNDEBUG -std=c++17 -DPOCKET_STATIC -DGGML_MAX_NAME=128 -pthread \
    -I"$src/src" -I"$src/ggml/include" -I. "$here/vulkan-worker.cpp" -o pocket-vulkan \
    libpocket-core.a ggml/src/libggml.a ggml/src/libggml-base.a \
    ggml/src/ggml-vulkan/libggml-vulkan.a -ldl ggml/src/libggml-base.a -lm "$vulkan" libyyjson.a
install -d "$here/bin"
install -m644 "$src/LICENSE" "$here/bin/LICENSE.pockettts.cpp"
install -m644 "$src/ggml/LICENSE" "$here/bin/LICENSE.ggml"
install -m755 pocket-vulkan "$here/bin/pocket-vulkan"

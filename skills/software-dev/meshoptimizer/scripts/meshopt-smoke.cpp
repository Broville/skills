// Original Broville fixture. Compiles against a separately supplied meshoptimizer.
// No asset or dependency downloads, filesystem changes, or GPU access.
#include "meshoptimizer.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <vector>

using Vertex = std::array<float, 5>; // xyz, uv: no uninitialized padding
using Triangle = std::array<Vertex, 3>;

static Triangle canonical_cycle(const Triangle& t) {
    const Triangle r1{t[1], t[2], t[0]};
    const Triangle r2{t[2], t[0], t[1]};
    return std::min(t, std::min(r1, r2)); // orientation preserved
}

int main() {
    const Vertex a0{0,0,0,0,0}, a1{0,0,0,1,0}, b{1,0,0,1,0},
                 c{1,1,0,1,1}, d{0,1,0,0,1};
    const std::vector<Vertex> source{a0,b,c, a0,c,d, a1,b,d};
    std::vector<unsigned int> remap(source.size());
    const std::size_t unique = meshopt_generateVertexRemap(
        remap.data(), nullptr, source.size(), source.data(),
        source.size(), sizeof(Vertex));
    if (unique != 5 || remap[0] != remap[3] ||
        remap[2] != remap[4] || remap[0] == remap[6]) return 1;

    std::vector<unsigned int> indices(source.size());
    std::vector<Vertex> vertices(unique);
    meshopt_remapIndexBuffer(indices.data(), nullptr, indices.size(), remap.data());
    meshopt_remapVertexBuffer(vertices.data(), source.data(), source.size(), sizeof(Vertex), remap.data());
    meshopt_optimizeVertexCache(indices.data(), indices.data(), indices.size(), vertices.size());
    std::vector<Vertex> compact(vertices.size());
    const auto count = meshopt_optimizeVertexFetch(
        compact.data(), indices.data(), indices.size(), vertices.data(),
        vertices.size(), sizeof(Vertex));
    if (count != unique) return 2;

    std::vector<Triangle> before, after;
    for (std::size_t i = 0; i < source.size(); i += 3) {
        before.push_back(canonical_cycle({source[i], source[i+1], source[i+2]}));
        if (indices[i] >= count || indices[i+1] >= count || indices[i+2] >= count) return 3;
        after.push_back(canonical_cycle({compact[indices[i]], compact[indices[i+1]], compact[indices[i+2]]}));
    }
    std::sort(before.begin(), before.end());
    std::sort(after.begin(), after.end());
    if (before != after) return 4;
    std::cout << "PASS: 3 triangles, 5 unique vertices, UV seam and winding preserved\n";
}

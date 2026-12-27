# Interfaces carried by flows that bring them back, as the package's example
# interface_advection/interface_advection.jl runs them (about two minutes): Rider & Kothe's (1998) single
# vortex on N × N cells for N = 32 to 256 and Zalesak's (1979) slotted disk for N = 50 to 400, as a volume
# fraction and as a conservative level set: the interface's largest distance from the exact one at the
# start and at the end, the change in the disk's volume and the extreme fractions; and the segments
# of the interfaces that the page draws.
include(joinpath(@__DIR__, "..", "common.jl"))
include(joinpath(EXAMPLES, "interface_advection", "helpers.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
IncompressibleCFD.LinearAlgebra.BLAS.set_num_threads(1)

const METHODS = (("volume of fluid", PLIC()), ("level set", LevelSet()))
# The grids of each shape, and those whose interfaces the page draws
const SHAPES = (("vortex", :vortex, (32, 64, 128, 256), (32, 64, 128)),
                ("slotted disk", :zalesak, (50, 100, 200, 400), (50, 100, 200)))

rows, segments = [], []
function draw!(method, scheme, shape, N, time, C, r)
    for (p, q) in interface_segments(C, r.grid, r.bcs, scheme)
        push!(segments, (method, shape, N, time, (round(v; digits = 5) for v in (p[1], p[2], q[1], q[2]))...))
    end
end
for (method, scheme) in METHODS
    for (name, shape, grids, drawn) in SHAPES, N in grids
        r = run_shape(shape, N; method = scheme)
        push!(rows, (method, name, N, r.error0, r.error, r.volume, r.cmin, r.cmax))
        N in drawn && draw!(method, scheme, name, N, 1, r.r.final, r.r)
        println("$method, $name, N = $N: $(r.error)"); flush(stdout)
    end
    # The vortex's spiral, where the flow turns back
    half = advect_fraction(vortex_disk, vortex; N = 128, tend = VORTEX_T / 2, steps = 4 * 128, method = scheme)
    draw!(method, scheme, "vortex", 128, 0.5, half.final, half)
end
columns(rows) = (getindex.(rows, k) for k in eachindex(first(rows)))
write_csv(joinpath(OUT, "interface_advection.csv"),
          ["Interfaces carried once round on N x N cells: their largest distance from the exact one at the start and",
           "at the end, the relative change in the disk's volume, and the least and the largest fraction"],
          ["method", "shape", "N", "error_start", "error_end", "volume_change", "c_min", "c_max"], columns(rows)...)
write_csv(joinpath(OUT, "interface_advection_segments.csv"),
          ["The interfaces' segments, from (x1, y1) to (x2, y2), at the time as a fraction of the whole"],
          ["method", "shape", "N", "time", "x1", "y1", "x2", "y2"], columns(segments)...)

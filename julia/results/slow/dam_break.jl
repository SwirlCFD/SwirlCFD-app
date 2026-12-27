# Martin & Moyce's (1952) collapsing water column, as the package's example dam_break/dam_break.jl runs
# it (about 8 minutes): a column of water 2.25 inches wide and twice as high in air, on 2N × N cells for
# N = 40, 80 and 160 with RK3CN at its default step from rest to t = 2.5, before the front reaches the far
# wall, the water a volume fraction and a conservative level set: the surge front and the residual
# column's height against time, and both at Martin & Moyce's positions and times.
include(joinpath(@__DIR__, "..", "common.jl"))
include(joinpath(EXAMPLES, "dam_break", "helpers.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
IncompressibleCFD.LinearAlgebra.BLAS.set_num_threads(1)

history, fronts, heights = [], [], []
for (method, level_set) in (("volume of fluid", false), ("level set", true)), N in (40, 80, 160)
    r = run_dam(N; level_set)
    c = compare(r)
    # Every fifth record, 0.05 apart, and the last
    for k in unique([1:5:length(r.t); length(r.t)])
        push!(history, (method, N, r.t[k], r.Z[k], r.H[k]))
    end
    append!(fronts, [(method, N, r.s.iters, Z, T) for (Z, T) in zip(FRONT.Z, c.T)])
    append!(heights, [(method, N, r.s.iters, τ, H) for (τ, H) in zip(COLUMN.τ, c.H)])
    println("$method, $(2N) x $N: $(r.s.iters) steps"); flush(stdout)
end
columns(rows) = (getindex.(rows, k) for k in eachindex(first(rows)))
write_csv(joinpath(OUT, "dam_break_history.csv"),
          ["The surge front Z = z/a and the residual column's height H over its first against t in sqrt(a/g), on",
           "2N x N cells"],
          ["method", "N", "t", "Z", "H"], columns(history)...)
write_csv(joinpath(OUT, "dam_break_front.csv"),
          ["The times T = sqrt(2) t at which the surge front reaches Martin & Moyce's positions Z"],
          ["method", "N", "steps", "Z", "T"], columns(fronts)...)
write_csv(joinpath(OUT, "dam_break_column.csv"),
          ["The residual column's height H at Martin & Moyce's times t"],
          ["method", "N", "steps", "t", "H"], columns(heights)...)
const SCAN = "Martin & Moyce (1952), Phil. Trans. R. Soc. A 244, 312-324, the plane collapse of the 2.25 inch column, n^2 = 2:"
write_csv(joinpath(OUT, "martin_moyce_front.csv"),
          [SCAN, "Table 2, the surge front Z against T = sqrt(2) t, each record's time normalized to T = 1.19 at Z = 1.44"],
          ["Z", "T"], FRONT.Z, FRONT.T)
write_csv(joinpath(OUT, "martin_moyce_column.csv"),
          [SCAN, "Table 6, the residual column's height H against t, from when the column's release was switched on"],
          ["t", "H"], COLUMN.τ, COLUMN.H)

# The two rising bubbles of Hysing et al. (2009), as the package's example rising_bubble/rising_bubble.jl
# runs them: density ratios 10 and 1000 on N × 2N cells for N = 64, 128 and 256, with RK3CN at its
# default step from rest to t = 3, the fluids told apart by a phase field, its interface 2ε wide for
# ε = 2h and its mobility 1e-5, a volume fraction and a conservative level set (about an hour and a
# half). The benchmark's time series state no licence, so none is kept here: only the quantities
# the package's README of the example takes from them.
include(joinpath(@__DIR__, "..", "common.jl"))
include(joinpath(EXAMPLES, "rising_bubble", "helpers.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
IncompressibleCFD.LinearAlgebra.BLAS.set_num_threads(1)

const METHODS = (("phase field", (;)), ("volume of fluid", (; vof = true)), ("level set", (; level_set = true)))

rows, history = [], []
for case in (1, 2), (method, options) in METHODS, N in (64, 128, 256)
    r = run_bubble(case, N; options...)
    b, e = benchmark(r.series; second_peak = case == 2), early_benchmark(r.series)
    push!(rows, (case, method, N, r.s.iters, b.c_min, b.t_c, b.v1, b.t_v1, b.v2, b.t_v2, b.yc, e.c2, e.yc2))
    # Every third record, 0.03 apart, and the last
    s = r.series
    for k in unique([1:3:length(s.t); length(s.t)])
        push!(history, (case, method, N, s.t[k], s.circ[k], s.yc[k], s.vc[k]))
    end
    println("case $case, $method, N = $N: $(r.s.iters) steps"); flush(stdout)
end
columns(rows) = (getindex.(rows, k) for k in eachindex(first(rows)))
write_csv(joinpath(OUT, "rising_bubble.csv"),
          ["The rising bubbles of Hysing et al. (2009) on N x 2N cells: the least circularity and its time, the",
           "peak rise velocity before t = 1.5 and its time, for case 2 the peak after it and its time, the centre",
           "of mass's height at t = 3, and the circularity and the centre of mass's height at t = 2"],
          ["case", "method", "N", "steps", "c_min", "t_c", "v_1", "t_v1", "v_2", "t_v2", "y_3", "c_2", "y_2"],
          columns(rows)...)
write_csv(joinpath(OUT, "rising_bubble_history.csv"),
          ["The rising bubbles' circularity, height of the centre of mass and rise velocity against time"],
          ["case", "method", "N", "t", "circularity", "y", "v"], columns(history)...)
# The groups' finest meshes, as the package's README lists their quantities, and Aland & Voigt's
references = [(1, "TP2D", 0.9012, 1.904, 0.2417, 0.921, NaN, NaN, 1.0813, NaN, NaN),
              (1, "FreeLIFE", 0.9011, 1.875, 0.2421, 0.931, NaN, NaN, 1.0799, NaN, NaN),
              (1, "MooNMD", 0.9013, 1.900, 0.2417, 0.924, NaN, NaN, 1.0817, NaN, NaN),
              (1, "Aland & Voigt (2012)", 0.9045, 1.946, 0.2401, 0.946, NaN, NaN, 1.0785, NaN, NaN),
              (2, "TP2D", 0.5869, 2.400, 0.2524, 0.733, 0.2434, 2.071, 1.1380, 0.6913, 0.9165),
              (2, "FreeLIFE", 0.4647, 3.000, 0.2514, 0.728, 0.2440, 1.984, 1.1249, 0.6744, 0.9119),
              (2, "MooNMD", 0.5144, 2.999, 0.2502, 0.732, 0.2393, 2.060, 1.1376, 0.6902, 0.9152),
              (2, "Aland & Voigt (2012)", NaN, NaN, 0.2490, 0.754, NaN, NaN, NaN, 0.6722, 0.9098)]
write_csv(joinpath(OUT, "rising_bubble_references.csv"),
          ["Hysing et al. (2009), Int. J. Numer. Meth. Fluids 60, 1259-1288: the same quantities of the three",
           "groups' finest meshes, from the FEATFLOW benchmark's pages; and Aland & Voigt's (2012), Int. J. Numer.",
           "Meth. Fluids 69, 747-761, Model 3 with epsilon = 0.005, which stops at t = 2 in case 2"],
          ["case", "source", "c_min", "t_c", "v_1", "t_v1", "v_2", "t_v2", "y_3", "c_2", "y_2"], columns(references)...)

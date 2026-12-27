# Schäfer & Turek's (1996) cylinder in a channel, as the package's example
# cylinder_channel/cylinder_channel.jl runs it (about two hours): the benchmark's three cases on 20, 40
# and 80 cells across the cylinder, an immersed body, with RK3CN at its default step: case 1, steady at
# Re = 20, to its steady state; case 2, periodic at Re = 100, to t = 12, its last cycle measured; and
# case 3, the inflow rising and falling over 0 ≤ t ≤ 8. The drag, the lift, the pressure difference across the
# cylinder and the Strouhal number, with FEATFLOW's reference values; case 3's and case 2's last series;
# and case 2's vorticity at t = 12.
include(joinpath(@__DIR__, "..", "common.jl"))
include(joinpath(EXAMPLES, "cylinder_channel", "helpers.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
IncompressibleCFD.LinearAlgebra.BLAS.set_num_threads(1)

const NS = (20, 40, 80)
columns(rows) = (getindex.(rows, k) for k in eachindex(first(rows)))
values_, series, field = [], [], []
note(case, n, steps, found) = append!(values_, [(case, n, steps, string(k), v) for (k, v) in pairs(found)])

# About `most` of the samples of a run's series, evenly spaced, and the last
function keep!(case, n, s, most)
    for k in unique([1:max(1, length(s.t) ÷ most):length(s.t); length(s.t)])
        push!(series, (case, n, s.t[k], s.cd[k], s.cl[k], s.dp[k]))
    end
end

# The vorticity at every fourth node of the grid outside the cylinder
function vorticity!(st)
    g = st.grid
    for j in 4:4:g.Ny-1, i in 4:4:g.Nx-1
        x, y = i * g.dx, j * g.dy
        hypot(x - 0.2, y - 0.2) < 0.05 + 2 * g.dx && continue
        ω = (st.V[i+2, j+1] - st.V[i+1, j+1]) / g.dx - (st.U[i+1, j+2] - st.U[i+1, j+1]) / g.dy
        push!(field, (round(x; digits = 4), round(y; digits = 4), round(ω; sigdigits = 4)))
    end
end

for n in NS
    r = run_cylinder(1, n)
    note(1, n, r.s.iters, (; r.cd, r.cl, r.dp))
    println("case 1, D/h = $n: $(r.s.iters) steps"); flush(stdout)
end
for n in NS
    r = run_cylinder(2, n; tfrom = 10.0)
    c = last_cycle(r.series.t, r.series.cd, r.series.cl)
    note(2, n, r.s.iters, (; c.cd_min, c.cd_max, c.cl_min, c.cl_max, c.St))
    keep!(2, n, r.series, 400)
    n == 40 && vorticity!(r.s.state)
    println("case 2, D/h = $n: $(r.s.iters) steps"); flush(stdout)
end
for n in NS
    r = run_cylinder(3, n)
    m = maxima(r.series.t, r.series.cd, r.series.cl)
    note(3, n, r.s.iters, (; m.cd_max, m.t_cd, m.cl_max, m.t_cl, dp8 = r.series.dp[end]))
    keep!(3, n, r.series, 400)
    println("case 3, D/h = $n: $(r.s.iters) steps"); flush(stdout)
end

write_csv(joinpath(OUT, "cylinder_channel.csv"),
          ["The cylinder in a channel on n cells across it: the drag and lift coefficients cd and cl and the pressure",
           "difference dp of case 1; the last cycle's extremes and the Strouhal number St of case 2; and case 3's",
           "maxima, when they occur, and dp at t = 8"],
          ["case", "n", "steps", "quantity", "value"], columns(values_)...)
write_csv(joinpath(OUT, "cylinder_channel_series.csv"),
          ["The drag and lift coefficients and the pressure difference against time, case 2's from t = 10"],
          ["case", "n", "t", "cd", "cl", "dp"], columns(series)...)
write_csv(joinpath(OUT, "cylinder_channel_vorticity.csv"),
          ["Case 2's vorticity at t = 12 on 40 cells across the cylinder, at every fourth node"],
          ["x", "y", "vorticity"], columns(field)...)
references = [(case, string(k), v) for (case, found) in ((1, CASE1), (2, CASE2), (3, CASE3)) for (k, v) in pairs(found)]
write_csv(joinpath(OUT, "cylinder_channel_references.csv"),
          ["FEATFLOW's reference values of Schaefer & Turek's (1996) benchmarks, from its pages 2D-1, 2D-2 and 2D-3",
           "(wwwold.mathematik.tu-dortmund.de/~featflow): case 1 Nabh's, cases 2 and 3 its finest level's"],
          ["case", "quantity", "value"], columns(references)...)

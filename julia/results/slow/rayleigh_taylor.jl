# The Rayleigh-Taylor instability at Atwood number 0.5, as the package's example
# rayleigh_taylor/rayleigh_taylor.jl runs it, a phase field on N × 4N cells with RK3CN at its default
# step (about 10 minutes): a small wave's growth rate against the linear theory of the interface's own
# profile and of a sharp one, with the interface ε = 0.02 wide on every grid and then ε = 2h; and the
# instability at Re = 3000 to t* = t√(Ag) = 3, its bubble's front and its spike's tip on each grid,
# and the finest grid's phase field at the end.
include(joinpath(@__DIR__, "..", "common.jl"))
include(joinpath(EXAMPLES, "rayleigh_taylor", "helpers.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
IncompressibleCFD.LinearAlgebra.BLAS.set_num_threads(1)

const GRIDS = (64, 128, 256)
columns(rows) = (getindex.(rows, k) for k in eachindex(first(rows)))

growth, waves = [], []
for (width, ε) in (("fixed", N -> 0.02), ("2h", N -> 2 / N)), N in GRIDS
    r = run_linear(N; width = ε(N))
    push!(growth, (width, N, ε(N), r.s.iters, fit_growth(r.t, r.a), profile_growth(ε(N)), sharp_growth()))
    width == "2h" && append!(waves, [(N, t, a / 1e-3) for (t, a) in zip(r.t, r.a)])
    println("small wave, ε $width, N = $N: $(r.s.iters) steps"); flush(stdout)
end
write_csv(joinpath(OUT, "rayleigh_taylor_growth.csv"),
          ["A small wave's growth rate n on N x 4N cells, the interface epsilon wide, and the linear theory's",
           "for the interface's own profile and for a sharp interface, sqrt(A g k)"],
          ["width", "N", "epsilon", "steps", "n", "profile", "sharp"], columns(growth)...)
write_csv(joinpath(OUT, "rayleigh_taylor_wave.csv"),
          ["The small wave's amplitude over its first one against time, epsilon = 2h"],
          ["N", "t", "amplitude"], columns(waves)...)

fronts_, field = [], []
for N in GRIDS
    r = run_nonlinear(N)
    append!(fronts_, [(N, r.s.iters, t, b, s) for (t, b, s) in zip(r.t, r.bubble, r.spike)])
    if N == last(GRIDS)
        # Means over 4 x 4 cells, from y = 0.25 to 3.25, which holds the bubble and the spike
        φ, m = r.s.state.C.φ[2:N+1, 2:4N+1], N ÷ 64
        for j in 17:208, i in 1:64
            mean = sum(@view φ[(i-1)*m+1:i*m, (j-1)*m+1:j*m]) / m^2
            push!(field, ((i - 0.5) / 64, (j - 0.5) / 64, round(mean; digits = 3)))
        end
    end
    println("instability, N = $N: $(r.s.iters) steps"); flush(stdout)
end
write_csv(joinpath(OUT, "rayleigh_taylor_fronts.csv"),
          ["The bubble's front (x = 0) and the spike's tip (x = 1/2) above the undisturbed interface against",
           "t* = t sqrt(A g), on N x 4N cells"],
          ["N", "steps", "t", "bubble", "spike"], columns(fronts_)...)
write_csv(joinpath(OUT, "rayleigh_taylor_field.csv"),
          ["The phase field at t* = 3 on 256 x 1024 cells, 1 in the heavier fluid and -1 in the lighter: means over",
           "4 x 4 cells"],
          ["x", "y", "phi"], columns(field)...)

# Snapshots in time of three unsteady flows, which the pages play (about two minutes), each on one grid
# of the package's examples: Hysing et al.'s (2009) rising bubbles on 64 × 128 cells and Martin & Moyce's
# (1952) dam break on 160 × 80, their fluids told apart by a volume fraction, as the segments of their
# interfaces; and Schäfer & Turek's (1996) cylinder in a channel at Re = 100 on 20 cells across it, its
# vorticity over one cycle once the shedding is periodic. With RK3CN at its default step, each snapshot
# the first step at or after its time.
include(joinpath(@__DIR__, "..", "common.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
SwirlCFD.LinearAlgebra.BLAS.set_num_threads(1)

# Runs a problem to the last of the times, and hands the state to take(k, state) at the first step at
# or after the k-th of them
function snapshots(take, pb, disc, times)
    k = Ref(1)
    function record(st, t, it)
        while k[] <= length(times) && t >= times[k[]] - 1e-9
            take(k[], st)
            k[] += 1
        end
        return nothing
    end
    s = simulate(pb, disc, RK3CN(); tend = last(times), callback = record)
    k[] == length(times) + 1 || error("only $(k[] - 1) of $(length(times)) snapshots")
    return s
end

segments = []
function interfaces!(flow, pb, disc, times)
    s = snapshots(pb, disc, times) do k, st
        for (p, q) in interface_segments(st, pb, :c)
            push!(segments, (flow, times[k], (round(v; digits = 4) for v in (p[1], p[2], q[1], q[2]))...))
        end
    end
    println("$flow: $(s.iters) steps"); flush(stdout)
end
for case in (1, 2)
    interfaces!("bubble $case", RisingBubble(; case, vof = true), MAC2(64, 128), 0.0:0.1:3.0)
end
interfaces!("dam break", DamBreak(), MAC2(160, 80; scheme = VanLeer()), 0.0:0.1:2.5)

# One cycle, of FEATFLOW's Strouhal number 0.30188 = D/(Ū T) with D = 0.1 and Ū = 1, in twelfths; the
# vorticity at every second node up to x = 1.5, outside the cylinder
const CYCLE = 0.1 / 0.30188
const FRAMES = 12
vorticity = Dict{Tuple{Float64, Float64}, Vector{Int}}()
s = snapshots(CylinderInChannel(case = 2), MAC2(440, 82), 12 - CYCLE .+ CYCLE / FRAMES .* (0:FRAMES-1)) do k, st
    g = st.grid
    for j in 2:2:g.Ny-1, i in 2:2:g.Nx-1
        x, y = i * g.dx, j * g.dy
        (x > 1.5 || hypot(x - 0.2, y - 0.2) < 0.05 + 2 * g.dx) && continue
        ω = (st.V[i+2, j+1] - st.V[i+1, j+1]) / g.dx - (st.U[i+1, j+2] - st.U[i+1, j+1]) / g.dy
        push!(get!(vorticity, (round(x; digits = 4), round(y; digits = 4)), Int[]), round(Int, ω))
    end
end
println("cylinder: $(s.iters) steps"); flush(stdout)

columns(rows) = (getindex.(rows, k) for k in eachindex(first(rows)))
write_csv(joinpath(OUT, "unsteady_interfaces.csv"),
          ["The interfaces' segments, from (x1, y1) to (x2, y2), of Hysing et al.'s two rising bubbles on 64 x 128",
           "cells and of the dam break on 160 x 80, a volume fraction, at the first step at or after each time t"],
          ["flow", "t", "x1", "y1", "x2", "y2"], columns(segments)...)
nodes = sort!(collect(keys(vorticity)))
write_csv(joinpath(OUT, "unsteady_vorticity.csv"),
          ["The vorticity behind Schaefer & Turek's cylinder at Re = 100 on 20 cells across it, at every second node,",
           "in the twelfths w0 to w11 of a cycle of 0.1 / 0.30188 = 0.331"],
          ["x", "y", ("w$k" for k in 0:FRAMES-1)...], first.(nodes), last.(nodes),
          ([vorticity[node][k] for node in nodes] for k in 1:FRAMES)...)

# The order in space of the DGSEM with each turbulence model, a phase field and two fluids, and in 3D, as
# SwirlCFD-Verification's convergence/dgsem_turbulence_mms.jl, phase_field_mms.jl, two_fluids_mms.jl and
# three_d_mms.jl find it: from the exact state to t = 0.5 with RK3CN at its default step, on K elements of
# degree 2, 3 and 4 across the domain, the largest errors (L∞) of the velocity, the pressure (its mean
# removed) and each of the model's fields. The turbulence models run against manufactured_turbulence, the
# phase fields against manufactured_phase_field between walls (the generic manufactured flow), the two
# fluids having densities 10 and 1 and viscosities 0.05 and 0.005, and the flow in 3D against
# ManufacturedSolution3D at Re = 10 in a cube of no-slip walls and the Beltrami flow at Re = 100.
include(joinpath(@__DIR__, "..", "common.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
SwirlCFD.LinearAlgebra.BLAS.set_num_threads(1)

const DEGREES = (2, 3, 4)
const FIELDS = Dict(:k => "k", :ε => "epsilon", :ω => "omega", :ν̃ => "nu_tilde", :φ => "phi")
turbulent(model) = manufactured_turbulence(; model)
phases(fluids) = manufactured_phase_field(ManufacturedSolution(generic = true, transient = true); transient = true, fluids)
const STUDIES = (("k-epsilon", (4, 8, 16), turbulent(KEpsilon(wall_functions = false))),
                 ("Launder-Sharma", (4, 8, 16), turbulent(LaunderSharmaKEpsilon())),
                 ("Chien", (4, 8, 16), turbulent(ChienKEpsilon())),
                 ("k-omega", (4, 8, 16), turbulent(KOmega())),
                 ("SST", (4, 8, 16), turbulent(KOmegaSST())),
                 ("Spalart-Allmaras", (4, 8, 16), turbulent(SpalartAllmaras())),
                 ("phase field", (4, 8, 16), phases(nothing)),
                 ("two fluids", (4, 8, 16), phases(TwoFluids(densities = (10.0, 1.0), viscosities = (0.05, 0.005)))),
                 ("3D walls", (2, 4, 8), ManufacturedSolution3D(Re = 10.0, transient = true)),
                 ("3D Beltrami", (2, 4, 8), BeltramiFlow(Re = 100.0)))

rows = []
for (study, ns, pb) in STUDIES, p in DEGREES
    t = @elapsed r = mms_convergence(K -> DGSEM(K, p), ns; pb, tend = 0.5)
    for (field, errors) in (("velocity", r.eu), ("pressure", r.ep), (FIELDS[f] => r.et[f] for f in keys(r.et))...,
                            (FIELDS[f] => r.ec[f] for f in keys(r.ec))...)
        append!(rows, [(study, p, K, field, e) for (K, e) in zip(r.ns, errors)])
    end
    println(study, ", degree ", p, ": ", round(t, digits = 1), " s"); flush(stdout)
end
write_csv(joinpath(OUT, "mms_dgsem.csv"),
          ["The largest errors (L-infinity) of the DGSEM on K elements of degree p across the domain, from the",
           "exact state to t = 0.5 with RK3CN, against manufactured solutions with each turbulence model, a phase",
           "field and two fluids of density ratio 10, and in 3D: the velocity, the pressure (its mean removed)",
           "and each of the model's fields"],
          ["study", "p", "n", "field", "error"], (getindex.(rows, k) for k in 1:5)...)

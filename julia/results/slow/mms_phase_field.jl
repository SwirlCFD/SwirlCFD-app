# The order in space with a phase field against the package's manufactured_phase_field, as its studies
# phase_field_mms.jl and two_fluids_mms.jl find it: MAC2 from the exact state to t = 0.5 with RK3CN at its
# default step on 16 to 128 cells across the domain, the largest errors (L∞) of the velocity, the pressure
# (its mean removed) and φ, with fluids of equal densities and with two of densities 10 and 1 and
# viscosities 0.05 and 0.005, between walls (the generic manufactured flow) and across periodic sides (the
# Taylor-Green vortex).
include(joinpath(@__DIR__, "..", "common.jl"))
# One BLAS thread, as the package's examples take: runs side by side otherwise hold each other up
IncompressibleCFD.LinearAlgebra.BLAS.set_num_threads(1)

const NS = (16, 32, 64, 128)
const FLUIDS = ((1, nothing), (10, TwoFluids(densities = (10.0, 1.0), viscosities = (0.05, 0.005))))
const FLOWS = (("walls", ManufacturedSolution(generic = true, transient = true)),
               ("periodic", TaylorGreenVortex(periodic = true)))

rows = []
for (ratio, fluids) in FLUIDS, (flow, base) in FLOWS
    r = mms_convergence(n -> MAC2(n), NS; pb = manufactured_phase_field(base; transient = true, fluids), tend = 0.5)
    for (field, errors) in (("velocity", r.eu), ("pressure", r.ep), ("phi", r.ec.φ))
        append!(rows, [(ratio, flow, n, field, e) for (n, e) in zip(r.ns, errors)])
    end
    println("density ratio $ratio, $flow"); flush(stdout)
end
write_csv(joinpath(OUT, "mms_phase_field.csv"),
          ["The largest errors (L-infinity) of manufactured_phase_field on MAC2, from the exact state to t = 0.5 with",
           "RK3CN, against the cells across the domain: the velocity, the pressure (its mean removed) and phi, with",
           "the fluids' density ratio, between walls and across periodic sides"],
          ["density_ratio", "flow", "n", "field", "error"], (getindex.(rows, k) for k in 1:5)...)

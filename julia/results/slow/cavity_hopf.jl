# The first Hopf bifurcation of the lid-driven cavity, from the results that SwirlCFD-Verification
# records of its validation/cavity_hopf, whose runs take up to three hours each: the growth rate and the
# angular frequency of the least stable oscillation of the steady flow on MAC2's uniform cells, from the
# flow's runs and from the eigenvalues of the flow linearized about it, and the critical Reynolds number,
# where the growth rate vanishes, against published ones.
include(joinpath(@__DIR__, "..", "common.jl"))
using Downloads

#: The commit of SwirlCFD-Verification whose results these are, later than that of its examples.
const RECORDED = "4b97e7f3fd6fa3fffeb81bb482139d461716adfe"
recorded(name) = readlines(Downloads.download(
    "https://raw.githubusercontent.com/SwirlCFD/SwirlCFD-Verification/$RECORDED/results/$name.txt"))
number(text) = parse(Float64, text) + 0.0      # which writes −0 as 0

runs, modes = recorded("cavity_hopf"), recorded("cavity_hopf_modes")
version(lines) = match(r"SwirlCFD (\S+)", first(lines))[1]
rates, critical = [], []
for line in runs
    # N, Re, σ and ω; then N or the extrapolation, Re_c and ω_c
    row = match(r"^\s+(\d+)\s+(\d+)\s+([-+]\d\.\d+)\s+(\d\.\d+)\s", line)
    row === nothing || push!(rates, ("runs", parse(Int, row[1]), number.(row.captures[2:4])..., version(runs)))
    row = match(r"^\s+(N = (\d+)|extrapolated)\s+Re_c =\s+(\S+)\s+ω_c = (\S+)", line)
    row === nothing && continue
    Re, omega = number(row[3]), number(row[4])
    push!(critical, (row[2] === nothing ? "extrapolated" : "runs",
                     row[2] === nothing ? NaN : parse(Int, row[2]), Re, Re, omega, version(runs)))
end
N = parse(Int, match(r"on (\d+) × \d+ cells", modes[2])[1])
for line in modes
    row = match(r"^\s+(\d+\.\d)\s+([-+]\d\.\d+)\s+(\d\.\d+)\s", line)
    row === nothing || push!(rates, ("eigenvalues", N, number.(row.captures)..., version(modes)))
    row = match(r"^\s+Re_c = (\S+)\s+ω_c = (\S+)", line)
    row === nothing && continue
    Re, omega = number.(row.captures)
    push!(critical, ("eigenvalues", N, Re, Re, omega, version(modes)))
end
length(rates) == 8 || error("the oscillation has $(length(rates)) rows, not 8")
length(critical) == 4 || error("the bifurcation has $(length(critical)) rows, not 4")

# The published values, as validation/cavity_hopf's README gives them: a value, or an interval
push!(critical, ("King et al. (2026)", NaN, 8015.0, 8015.0, 2.83, "reference"),
      ("Auteri et al. (2002)", NaN, 8017.6, 8018.8, NaN, "reference"),
      ("Bruneau & Saad (2006)", NaN, 8000.0, 8050.0, NaN, "reference"))

write_csv(joinpath(OUT, "cavity_hopf_rates.csv"),
          ["The least stable oscillation of the lid-driven cavity's steady flow on N x N uniform cells of MAC2: its",
           "growth rate sigma and angular frequency omega at each Re, from the flow's runs and from the eigenvalues"],
          ["method", "N", "re", "sigma", "omega", "version"], (getindex.(rates, k) for k in 1:6)...)
write_csv(joinpath(OUT, "cavity_hopf_critical.csv"),
          ["The Reynolds number at which that growth rate vanishes, from re_low to re_high where a source gives an",
           "interval, and the angular frequency there: on N x N cells, extrapolated from the runs' two grids at",
           "second order, and as King, Kaszas, Buza, Jussiau & Haller (2026), Auteri, Parolini & Quartapelle (2002)",
           "and Bruneau & Saad (2006) give it"],
          ["solution", "N", "re_low", "re_high", "omega", "version"], (getindex.(critical, k) for k in 1:6)...)

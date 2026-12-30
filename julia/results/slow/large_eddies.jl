# Large-eddy simulation against direct numerical simulation, from the results that SwirlCFD-Verification
# records of its validation/les_channel and validation/cubic_cavity, whose runs take up to four hours
# each: the turbulent channel at Re_τ = 178.12 on two grids against Moser, Kim & Mansour (1999), and the
# lid-driven cube at Re = 12 000 against Leriche & Gavrilakis (2000) and the large-eddy simulations of
# Bouffanais, Deville & Leriche (2007). Each row has the package's version that the results record.
include(joinpath(@__DIR__, "..", "common.jl"))
using Downloads

#: The commit of SwirlCFD-Verification whose results these are, later than that of its examples.
const RECORDED = "4b97e7f3fd6fa3fffeb81bb482139d461716adfe"
recorded(name) = readlines(Downloads.download(
    "https://raw.githubusercontent.com/SwirlCFD/SwirlCFD-Verification/$RECORDED/results/$name.txt"))
version(lines) = match(r"SwirlCFD (\S+)", first(lines))[1]
# The numbers of a line's columns, but for its percentages
numbers(line) = filter(!isnothing, tryparse.(Float64, split(line)))

channel = []
for name in ("les_channel", "les_channel_fine")
    lines = recorded(name)
    grid = replace(match(r"on (\d+ x \d+ x \d+) cells", lines[2])[1], " " => "")
    for line in lines
        isempty(line) && continue
        model = first(split(line))
        if model in ("none", "smagorinsky", "wale", "vreman", "dynamic")
            # U_b and U_c, the walls' shear stress, and k's peak and its height
            ub, uc, tau, k, y = numbers(line)[1:5]
            push!(channel, (grid, model, ub, uc, tau, k, y, version(lines)))
        elseif model == "DNS" && name == "les_channel"
            ub, uc, tau, k, y = numbers(line)
            push!(channel, ("reference", "DNS", ub, uc, tau, k, y, "reference"))
        end
    end
end
length(channel) == 8 || error("the channel's results have $(length(channel)) rows, not 8")
write_csv(joinpath(OUT, "les_channel.csv"),
          ["Large-eddy simulation of the turbulent channel at Re_tau = 178.12 on MAC2, averaged over t = 50 to 200,",
           "in wall units: the bulk and centreline velocities, the walls' viscous shear stress, and the peak of k",
           "and its height, against Moser, Kim & Mansour's (1999) direct numerical simulation"],
          ["grid", "model", "ub", "uc", "tau_w", "k_peak", "k_peak_y", "version"], (getindex.(channel, k) for k in 1:8)...)

cube = []
for (n, model) in ((32, "none"), (32, "wale"), (32, "vreman"), (32, "dynamic"), (48, "dynamic"))
    lines = recorded("cubic_cavity_$(n)_$model")
    for line in lines
        window = match(r"^\s*\[(\d+), 600\]", line)
        window === nothing && continue
        K, kappa = numbers(split(line, ')')[2])[1:2]
        push!(cube, ("$(n)x$(n)x$(n)", model, parse(Int, window[1]), K, kappa, version(lines)))
    end
    if (n, model) == (32, "none")
        for line in lines, name in ("DNS", "DSM", "DMM")
            startswith(strip(line), name) && push!(cube, ("reference", name, 0, numbers(line)[1:2]..., "reference"))
        end
    end
end
length(cube) == 18 || error("the cube's results have $(length(cube)) rows, not 18")
write_csv(joinpath(OUT, "les_cube.csv"),
          ["Large-eddy simulation of the lid-driven cube at Re = 12 000 on MAC2: the integrals of the mean kinetic",
           "energy K and of the fluctuations' kappa over the cube, averaged from the time start to 600 h/U0, against",
           "Leriche & Gavrilakis's (2000) direct numerical simulation (DNS) and the large-eddy simulations of",
           "Bouffanais, Deville & Leriche (2007) with the dynamic Smagorinsky (DSM) and mixed (DMM) models"],
          ["grid", "model", "start", "energy", "fluctuations", "version"], (getindex.(cube, k) for k in 1:6)...)

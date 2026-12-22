# Downloads slope from GitHub. Slope downloads polyscope, eigen, spdlog, fmt,
# yaml-cpp and luajit, so it is the only dependency declared here.
# Set GIT_TAG to a release (v0.3.1, ...) to use a fixed version.
include(FetchContent)
FetchContent_Declare(
  slope
  GIT_REPOSITORY https://github.com/baptiste-genest/slope.git
  GIT_TAG main
)
FetchContent_MakeAvailable(slope)

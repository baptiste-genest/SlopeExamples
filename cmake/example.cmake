# Builds one example. The manifest, the snippets and the shaders are listed as
# sources, so the IDE shows them next to the code. They are marked as headers, so
# the compiler does not read them. With CONFIGURE_DEPENDS, CMake finds the new
# files when you add one.
function(slope_example name)
    file(GLOB code   CONFIGURE_DEPENDS "*.cpp" "*.h")
    file(GLOB assets CONFIGURE_DEPENDS "*.yaml" "*.lua" "*.frag" "*.glsl" "*.tex")

    set_source_files_properties(${assets} PROPERTIES HEADER_FILE_ONLY TRUE)

    add_executable(${name} ${code} ${assets})
    target_link_libraries(${name} PRIVATE slope)

    source_group("deck" FILES ${assets})
endfunction()

cmake_minimum_required(VERSION 3.10)

if(CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_SOURCE_DIR)
    project(InsightCAEDocumentation NONE)
endif()

find_program(PANDOC pandoc)
find_package(Python3 COMPONENTS Interpreter)

if(PANDOC AND Python3_FOUND)
    # page order comes from the nav in mkdocs.yml (same as the web site)
    set(DOC_BASE ${CMAKE_CURRENT_SOURCE_DIR}/docs)
    file(GLOB_RECURSE DOC_SOURCES CONFIGURE_DEPENDS ${DOC_BASE}/*.md)
    set(DOC_COMBINED ${CMAKE_CURRENT_BINARY_DIR}/insightcae-manual.md)

    add_custom_command(
        OUTPUT ${DOC_COMBINED}
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tools/assemble_manual.py
            ${CMAKE_CURRENT_SOURCE_DIR}/mkdocs.yml
            ${DOC_COMBINED}
        DEPENDS
            ${CMAKE_CURRENT_SOURCE_DIR}/mkdocs.yml
            ${CMAKE_CURRENT_SOURCE_DIR}/tools/assemble_manual.py
            ${DOC_SOURCES}
        COMMENT "Assembling InsightCAE manual from mkdocs.yml nav"
        VERBATIM
    )

    add_custom_command(
        OUTPUT ${CMAKE_CURRENT_BINARY_DIR}/insightcae-manual.pdf
        COMMAND ${PANDOC}
            ${DOC_COMBINED}
            --toc
            --pdf-engine=xelatex
            --resource-path=${DOC_BASE}
            -o ${CMAKE_CURRENT_BINARY_DIR}/insightcae-manual.pdf
        DEPENDS ${DOC_COMBINED}
        COMMENT "Building InsightCAE manual PDF with pandoc"
        VERBATIM
    )

    add_custom_target(insightcae-manual
        DEPENDS ${CMAKE_CURRENT_BINARY_DIR}/insightcae-manual.pdf
    )
else()
    message(STATUS "pandoc or python3 not found -- PDF manual target will not be available")
endif()

// Three shaders, with no C++ code. Each .frag draws a whole picture, deck.yaml
// declares their inputs, and snippets.lua gives the sources.
//
//   ./shaders --project_path shaders
#include "slope.h"

using namespace slope;

DeckLoader deck;

int main(int argc, char** argv)
{
    deck.init("shaders", "deck.yaml", argc, argv);
    deck.run();
    return 0;
}

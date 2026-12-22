// The scene, the motion and the shading are all in spheres.frag, and deck.yaml
// declares every number that it uses, so there is no C++ code to write.
//
//   ./spheres --project_path spheres
#include "slope.h"

using namespace slope;

DeckLoader deck;

int main(int argc, char** argv)
{
    deck.init("spheres", "deck.yaml", argc, argv);
    deck.run();
    return 0;
}

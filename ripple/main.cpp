// A mesh built in C++, an updater whose shape is a snippet section, and the two
// ways of showing a scalar field.
//
//   ./ripple --project_path ripple
#include "slope.h"

using namespace slope;

DeckLoader deck;

namespace {

constexpr int N = 128;

Mesh::MeshPtr sheet;
vecs rest;
scalars height;
scalars envelope;

// ripple/speed is declared in snippets.lua.
Params::ScalarParam amplitude;

void buildSheet()
{
    vecs V;
    Faces F;

    for (int j = 0; j <= N; ++j)
        for (int i = 0; i <= N; ++i)
            V.push_back(vec(2.0 * i / N - 1.0, 2.0 * j / N - 1.0, 0.0));

    auto id = [](int i, int j) { return size_t(j * (N + 1) + i); };
    for (int j = 0; j < N; ++j)
        for (int i = 0; i < N; ++i) {
            F.push_back({id(i, j), id(i + 1, j), id(i + 1, j + 1)});
            F.push_back({id(i, j), id(i + 1, j + 1), id(i, j + 1)});
        }

    sheet = Mesh::Add(V, F);
    rest = V;
    height.assign(V.size(), 0.0);

    envelope.clear();
    for (const auto& v : V)
        envelope.push_back(std::exp(-1.5 * v.head<2>().squaredNorm()));
}

} // namespace

int main(int argc, char** argv)
{
    deck.init("ripple", "deck.yaml", argc, argv);

    buildSheet();

    // it has bounds, so the Tuner shows a slider. Press A to open it, Ctrl+S to save.
    amplitude = Params::Add("ripple/amplitude", 0.18, 0.0, 0.5);

    // Any polyscope quantity can become a primitive, and the deck can then show
    // it on its own slide.
    auto field = AddPolyscopeQuantity(
        sheet->pc->addVertexScalarQuantity("height", Vec::Zero((int)rest.size())));
    field->q->setColorMap("coolwarm");

    // MeshScalarField keeps a copy of the vertex values. Its intro first changes
    // the surface color to the color map, then shows the field.
    auto profile = MeshScalarField::Add(sheet, "envelope", envelope, "viridis");
    profile->color_split = 0.4;   // part of the intro used for the color change

    sheet->pc->setSurfaceColor(glm::vec3(0.93f, 0.90f, 0.86f));
    sheet->pc->setMaterial("wax");

    // The loop and the upload are compiled C++. The shape of the wave is a snippet
    // section, read again when you save the file.
    sheet->updater = [field](TimeObject) {
        auto wave = Snippet::fn<scalar(scalar)>("wave", 0.0);   // once per frame

        vecs V = rest;
        for (size_t i = 0; i < V.size(); ++i) {
            const scalar r2 = V[i].head<2>().squaredNorm();
            height[i] = (scalar)amplitude * wave(r2);
            V[i](2) = height[i];
        }
        sheet->updateMesh(V);

        field->q->updateData(Vec::Map(height.data(), (int)height.size()));
        // without a fixed range, polyscope adapts the colors to the data
        field->q->setMapRange({-0.25, 0.25});
    };

    // the names that deck.yaml uses with `object:`
    deck.registerObject("sheet", sheet);
    deck.registerObject("height", field);
    deck.registerObject("envelope", profile);

    deck.run();
    return 0;
}

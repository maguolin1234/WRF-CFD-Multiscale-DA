    // Create the source term, which lumps together the driving pressure gradient and mesoscale source terms
    // for advection of momentum and potential temperature.

    // Create the momentum sourc term.
    Info << "Creating the momentum source term, SourceU..." << endl;
    volVectorField SourceU
    (
        IOobject
        (
            "SourceU",
            runTime.timeName(),
            mesh,
            IOobject::READ_IF_PRESENT,
            IOobject::AUTO_WRITE
        ),
        mesh,
        dimensionedVector("SourceU",dimVelocity/dimTime,vector::zero)
    );

    Info << "Creating the potential temperature source term, SourceT..." << endl;
    
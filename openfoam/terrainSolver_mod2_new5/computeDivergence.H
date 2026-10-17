// Calculate divergence of velocity flux and display
{
    volScalarField divPhi = fvc::div(phi);
    volScalarField divPhiMag  = pow(pow(divPhi,2),0.5);
    scalar minLocalPhiContErr = min(divPhiMag).value();
    reduce(minLocalPhiContErr, minOp<scalar>());
    scalar maxLocalPhiContErr = max(divPhiMag).value();
    reduce(maxLocalPhiContErr, maxOp<scalar>());
    scalar avgLocalPhiContErr = divPhiMag.weightedAverage(mesh.V()).value();

    scalar globalSumPhiBoundary = 0.0;
    scalar globalSumAreaBoundary = 0.0;
    forAll(phi.boundaryField(), patchi)
    {
        scalar sumPhiBoundary = 0.0;
        scalar sumAreaBoundary = 0.0;
        const fvsPatchScalarField& phip = phi.boundaryField()[patchi];
        forAll(phip,i)
        {
           sumPhiBoundary += phip[i];
           sumAreaBoundary += mesh.boundary()[patchi].magSf()[i];
        }
        globalSumPhiBoundary += sumPhiBoundary;
        globalSumAreaBoundary += sumAreaBoundary;
    }

    reduce(globalSumPhiBoundary, sumOp<scalar>());
    reduce(globalSumAreaBoundary, sumOp<scalar>());
}

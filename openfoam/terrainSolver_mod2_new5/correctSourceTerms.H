{
   // Get the current time.
   scalar t = runTime.value();

   {
       // This is if the source is only given at one height.  In that case,
       // assume the source is set uniformly throughout the domain to the
       // given value as a function of time only.

   for (label j = 0; j < nPoints; ++j) { 
           vector s;
           volScalarField rAU("rAU", 1.0/UEqn.A());
       surfaceScalarField rAUf("(1|A(U))", fvc::interpolate(rAU));
          volVectorField dsVol("dsVol", SourceU);
        // Calculate the average wind velocity in the height range
        vector UWindI = vector::zero;
              //volVectorField::operator()() UOld = U.oldTime();

            List<scalar> sampleTimesUWind = uniqueTime;
           // List<vector> UWindList = ...;        // Wind velocities at sample times



    // Variables for time-based interpolation
            label startSampleUWind = -1;
            label endSampleUWind = -1;
            scalar sUWind = 0.0;

            // Find which time interval the current time falls into
            for (label ii = 0; ii < sampleTimesUWind.size() - 1; ++ii) {
                if (sampleTimesUWind[ii] <= t && t <= sampleTimesUWind[ii+1]) {
                    startSampleUWind = ii;
                    endSampleUWind = ii + 1;
                    break;
                }
            }

            // If current time is before the first sample time, use the first sample
            if (startSampleUWind == -1 && endSampleUWind == -1) {
                startSampleUWind = 0;
                endSampleUWind = 0;
            }

            // Calculate the interpolation factor s
            scalar startUWindTime = sampleTimesUWind[startSampleUWind];
            scalar endUWindTime = sampleTimesUWind[endSampleUWind];
          sUWind = (t - startUWindTime) / (endUWindTime - startUWindTime);

            // Interpolate UWind_NEW between the two nearest time points
             vector UWind_NEW = 
             (1 - sUWind) * UWindList2D[startSampleUWind][j] +
                sUWind * UWindList2D[endSampleUWind][j];

           //scalar t0=startUWindTime;
          //vector UWind_NEW = 
          //      UWindList2D[startSampleUWind][j];
           

      forAll (windHeightCells[j], celli)
        {
            
         UWindI += U[windHeightCells[j][celli]] * mesh.V()[windHeightCells[j][celli]];
        }
        reduce(UWindI,sumOp<vector>());
        UWindI = UWindI / windHeightCellVolumes[j];
              UWindI=  UWindI- (( UWindI & nUp) * nUp);

         //      vector UWind_NEW=UWindList[j];
               scalar rAUmean = (rAU.weightedAverage(mesh.V())).value();
           vector ds = (UWind_NEW-UWindI) / rAUmean;
 // Subtract off any vertical part.
           ds -= (ds & nUp) * nUp;

           // Apply relaxation.
           ds *= alpha;
          
           forAll(SourceU,i)
           {
                  const vector& cellCenter = mesh.C()[i];
                scalar distanceHorizontal = mag(vector(cellCenter.x(), cellCenter.y(),cellCenter.z()) - vector(referencePoints[j].x(), referencePoints[j].y(), cellCenter.z()));  
                    scalar distanceVertical = std::abs(cellCenter.z() - referencePoints[j].z());     
                  scalar wxy= 0; 
                                scalar wz= 0; 
                                 scalar wt= 0; 
                              scalar w= 0; 

            if (distanceHorizontal < radius_xyList[j])
            {
                wxy = (radius_xyList[j]*radius_xyList[j] - distanceHorizontal*distanceHorizontal)/(radius_xyList[j]*radius_xyList[j] + distanceHorizontal*distanceHorizontal);
            }
            else
            {
                wxy = 0;
            }  
                      if (distanceVertical< radius_zList[j])
            {
                wz =1- distanceVertical/ radius_zList[j];
            }
            else
            {
                wz = 0;
            }  
               //    if (std::abs(t - t0) < timeWindow / 2)
                                      //  {
                                   wt = 1;
                                //       }
                    //    else if (std::abs(t - t0) >= timeWindow / 2 && std::abs(t - t0) < timeWindow)
                                 //                 {
                                 //     wt = (timeWindow - std::abs(t - t0)) / (timeWindow / 2);
                                       //              }
                                    //  else 
                                      //        {
                                      // wt = 0; // 时间窗口之外，权重设置为 0
                                       //        }


                    w=wxy*wz*wt;
                     
               dsVol[i] = w*ds;
               SourceU[i] +=w* ds;
           }

          dsVol.correctBoundaryConditions();
           SourceU.correctBoundaryConditions();
           U += rAU * dsVol;
           U.correctBoundaryConditions();
           phi += rAUf * (fvc::interpolate(dsVol) & mesh.Sf());
       //  Otherwise, set the source as a function of height and time.
       
     } 
   }
   
}

    IOdictionary ABLProperties
    (
        IOobject
        (
            "ABLProperties",
            runTime.time().constant(),
            runTime,
            IOobject::MUST_READ,
            IOobject::NO_WRITE
        )
    );

    // PROPERTIES CONCERNING THE SOURCE TERMS.

       // Read in the heights at which the sources are given.

                            
           bool driveWindOn(readBool(ABLProperties.lookup("driveWindOn")));



       // Height at which horizontally-averaged wind vector is specified
       dimensionedScalar hWind(ABLProperties.lookup("hWind"));
       dimensionedScalar hWindWidth(ABLProperties.lookup("hWindWidth"));
        List<List<scalar> > profile_Table(ABLProperties.lookup("profile_Table"));
     scalar time0 =  readScalar(ABLProperties.lookup("time0"));  
      scalar timeWindow= readScalar(ABLProperties.lookup("timeWindow")); 



    scalarField timeList;
    List<point> referencePointsList;
    scalarField UWindSpeedList;
    scalarField UWindDirList;
    scalarField radius_xyList0;
    scalarField radius_zList0;
    scalarField radiusList0;

    // 假设 profile_Table 的每一行有 9 个元素
    // 分别是 time, referencePoint_x, referencePoint_y, referencePoint_z, UWindSpeed, UWindDir, radius_xy, radius_z, radius
    forAll(profile_Table, i) {
        timeList.append(profile_Table[i][0]);
        referencePointsList.append(point(
            profile_Table[i][1],
            profile_Table[i][2],
            profile_Table[i][3]
        ));
        UWindSpeedList.append(profile_Table[i][4]);
        UWindDirList.append(profile_Table[i][5]);
        radius_xyList0.append(profile_Table[i][6]);
        radius_zList0.append(profile_Table[i][7]);
        radiusList0.append(profile_Table[i][8]);
    }

    List<point> uniqueReferencePoints;
forAll(referencePointsList, i)
{
    point refPoint = referencePointsList[i];
    bool found = false;
    forAll(uniqueReferencePoints, j)
    {
        if (uniqueReferencePoints[j] == refPoint)
        {
            found = true;
            break;
        }
    }
    if (!found)
    {
        uniqueReferencePoints.append(refPoint);
    }
}

    scalarField uniqueTime;
forAll(timeList, i)
{
    scalar t = timeList[i];
    bool found = false;
    forAll(uniqueTime, j)
    {
        if (uniqueTime[j] == t)
        {
            found = true;
            break;
        }
    }
    if (!found)
    {
        uniqueTime.append(t+time0);
    }
}

    // 计算每个参考点的风矢量
    label nPoints = uniqueReferencePoints.size();
     label nTime = uniqueTime.size();
        Info << "nPoints : " << nPoints   << endl;
     Info << "nTime : " << nTime   << endl;
        Info << "uniqueTime : " << uniqueTime   << endl;
     Info << "uniqueReferencePoints : " << uniqueReferencePoints << endl;

  //  List<Vector<scalar>> UWindList(nPoints);
     List<scalar> radius_xyList(nPoints);
     List<scalar> radius_zList(nPoints);
     List<scalar> radiusList(nPoints);
    List<point> referencePoints(nPoints);
  for (label timeIndex = 0; timeIndex < 1; ++timeIndex) {
        //scalar current_time = uniqueTime[timeIndex];
        // 假设我们已经按时间点排序，或者需要找到当前时间点对应的数据索引
        // 这里需要根据实际情况调整
        // 例如，使用二分查找或索引映射

        // 内层循环遍历参考点
        for (label pointIndex = 0; pointIndex < nPoints; ++pointIndex) {
 
           radius_xyList[pointIndex]= radius_xyList0[pointIndex];
            radius_zList[pointIndex]= radius_zList0[pointIndex];
             radiusList[pointIndex]= radiusList0[pointIndex];
        referencePoints[pointIndex]= uniqueReferencePoints[pointIndex];
       }
}
 Info << "radius_xyList : " << radius_xyList << endl;
 Info << "radius_zList : " <<radius_zList<< endl;
 Info << "radiusList : " << radiusList << endl;


    List<List<Vector<scalar>>> UWindList2D(nTime, List<Vector<scalar>>(nPoints));
 
    // 外层循环遍历时间点
    for (label timeIndex = 0; timeIndex < nTime; ++timeIndex) {
        scalar current_time = uniqueTime[timeIndex];
        // 假设我们已经按时间点排序，或者需要找到当前时间点对应的数据索引
        // 这里需要根据实际情况调整
        // 例如，使用二分查找或索引映射

        // 内层循环遍历参考点
        for (label pointIndex = 0; pointIndex < nPoints; ++pointIndex) {
 
            scalar UWindSpeed = UWindSpeedList[pointIndex+ nPoints*timeIndex]; // 需要根据时间点和参考点索引重新组织数据
            scalar UWindDir = UWindDirList[pointIndex+ nPoints*timeIndex];     // 可能需要根据时间点重新获取数据
          
         Info << "Time: " << current_time << ", Reference Point: " << pointIndex << " -> "
              << "Wind Speed: " << UWindSpeed << ", Direction: " <<UWindDir << " degrees" << endl;

            // 转换风向为常规坐标系
            if (UWindDir > 180.0) {
                UWindDir -= 180.0;
            } else {
                UWindDir += 180.0;
            }
            UWindDir = 90.0 - UWindDir;
            if (UWindDir < 0.0) {
                UWindDir += 360.0;
            }
               UWindDir = UWindDir * ((Foam::constant::mathematical::pi)/180.0);

            // 计算风矢量
            vector UWindSpeedToVector;
            UWindSpeedToVector.x() = Foam::cos(UWindDir);
            UWindSpeedToVector.y() = Foam::sin(UWindDir);
            UWindSpeedToVector.z() = 0.0;
            UWindList2D[timeIndex][pointIndex] = UWindSpeed * UWindSpeedToVector;

            // 输出调试信息（可选）
          Info << "Time: " << current_time << ", Reference Point: " << pointIndex << " -> "
             << "Wind Speed: " << UWindList2D[timeIndex][pointIndex] << ", timeIndex: " <<timeIndex << "pointIndex " <<pointIndex << endl;
        }
    }

 



       // Relaxation factor on the pressure gradient control
       scalar alpha(ABLProperties.lookupOrDefault<scalar>("alpha",1.0));
     // Up index





    // PROPERTIES CONCERNING CORIOLIS FORCES

       // Planetary rotation period (hours)
       scalar planetaryRotationPeriod(readScalar(ABLProperties.lookup("planetaryRotationPeriod")));

       // Latitude on the planetary body (degrees)
       scalar latitude(readScalar(ABLProperties.lookup("latitude")));

       // Compute the planetary rotation vector
       label upIndex = 2;
                   
       vector nUp(vector::zero);
       nUp.z() = 1.0;

       vector Omega_;
       Omega_.x() = 0.0;
       Omega_.y() = ((2.0 * Foam::constant::mathematical::pi) / (max(1.0E-5,planetaryRotationPeriod)*3600.0)) * Foam::cos(latitude*Foam::constant::mathematical::pi/180.0);
       Omega_.z() = ((2.0 * Foam::constant::mathematical::pi) / (max(1.0E-5,planetaryRotationPeriod)*3600.0)) * Foam::sin(latitude*Foam::constant::mathematical::pi/180.0);
       uniformDimensionedVectorField Omega
       (
           IOobject
           (
               "Omega",
               runTime.constant(),
               mesh,
               IOobject::NO_READ,
               IOobject::NO_WRITE
           ),
           dimensionedVector("Omega",dimensionSet(0, 0, -1, 0, 0, 0, 0),Omega_)
       );

       Info << Omega << endl;       




    // PROPERTIES CONCERNING GATHERING STATISTICS


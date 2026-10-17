 

// 定义一维数组来存储多个体积值
List<scalar>  windHeightCellVolumes(nPoints);
// 定义二维数组来存储每个体积值对应的单元格索引
List<DynamicList<label>> windHeightCells(nPoints);

//DynamicList<label> windHeightCells;
//scalar windHeightCellVolumes  = 0.0;

// 确保参考点和半径数目一致
//if (nPoints !=radiusList.size()) {
  //  FatalError << "Number of reference points and radii must be the same!" << exit(FatalError);
//}

//forAll(windHeightCells, i) {
   // windHeightCells[i].clear();
//}

// 遍历每个单元格
for (label i = 0; i < nPoints; ++i) 
          {
              forAll(mesh.cells(), celli)
                     {
                   const vector& cellCenter = mesh.C()[celli];

    // 遍历每个参考点和对应的半径

          scalar distance = mag(vector(cellCenter.x(), cellCenter.y(),cellCenter.z()) - vector(referencePoints[i].x(), referencePoints[i].y(), referencePoints[i].z()));  
    
      //  const scalar radius = radiusList[0];
 

        if (distance <= radiusList[i]) 
                        {
            windHeightCells[i].append(celli);
            windHeightCellVolumes[i] += mesh.V()[celli];
                           }
    }

      reduce(windHeightCellVolumes[i], sumOp<scalar>());
}

 



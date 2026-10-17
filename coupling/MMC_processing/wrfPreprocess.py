# Convert OpenFOAM's x/y/z to lat/long and create the *_bd.dat files
import numpy as np
import os
import sys
print 'sys = ',sys.argv

#sys.path.append('/path/to/hpc_user/GoldWindNUAAExampleCases/ask_meso/MMC/1min/Askervein-m2m-test')
from inflowPrepMMC import inflowPrepMMC

# Askervein Latitude and longitude of physics site.

latsite = float(sys.argv[1])
lonsite = float(sys.argv[2])

latPhysicsSite = latsite
lonPhysicsSite = lonsite
rotation = 0.0
caseDir = os.getcwd()
#cellcenterDir = os.path.join(caseDir, 'constant/')


#boundaries = ['north','south','east','west','lower','upper']
boundaries = ['north','south','east','west']

# Declare instance of class for inflow boundaries.
physicsSite = inflowPrepMMC();
#westBoundary = inflowPrepMMC();
[xPhysicsSite,yPhysicsSite,UTMzonePhysicsSite] = physicsSite.LatLonToUTM_elem(latPhysicsSite,lonPhysicsSite)
[lat,lon] = physicsSite.UTMtoLatLon(xPhysicsSite,yPhysicsSite,UTMzonePhysicsSite)

# Create a rotation matrix about z.
theta = rotation * np.pi / 180.0
R = np.zeros((3,3))
R[2,2] = 1.0
R[0,0] = np.cos(theta)
R[0,1] = -np.sin(theta)
R[1,0] = np.sin(theta)
R[1,1] = np.cos(theta)

for i in range(len(boundaries)):
    boundaryDir = os.path.join(caseDir, './', boundaries[i])
    boundary = inflowPrepMMC()
    boundary.readBoundaryDataPoints( os.path.join(boundaryDir, 'points') )
    boundary.rotateXYZ(R)
    boundary.writeBoundaryDataPoints(os.path.join(boundaryDir, 'points.rotated'))
    boundary.writeDataWRFtoFOAM( os.path.join(boundaryDir, boundaries[i] +'_bc.dat') ,xPhysicsSite,yPhysicsSite,UTMzonePhysicsSite)
# **************************************************************************************************** #

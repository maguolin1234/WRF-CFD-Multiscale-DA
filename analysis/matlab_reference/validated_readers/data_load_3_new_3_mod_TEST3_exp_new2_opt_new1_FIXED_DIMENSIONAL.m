clc;
clear;

 %les
 data_les_x1= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=-0.1',15, 773);
 data_les_x2= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=-0.05',15, 773);
  data_les_x3= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0',15, 773);
  data_les_x4= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.05',15, 773);
 data_les_x5= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.1',15, 773);
 data_les_x6= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.15',15, 773);
 data_les_x7= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.2',15, 773);
  data_les_x8= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.25',15, 773);
  data_les_x9= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.3',15, 773);
  data_les_x10= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.35',15, 773);
 data_les_x11= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.4',15, 773);
 data_les_x12= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.45',15, 773);
data_les_x13= importfile_les_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_LES\x=0.5',15, 773);
 
 %h42_GEKO_NEW_mod3
  data_h42_GEKO_NEW_mod3_x1= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=-0.1',43,802);
 data_h42_GEKO_NEW_mod3_x2= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=-0.05',43,802);
  data_h42_GEKO_NEW_mod3_x3= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0',43,802);
  data_h42_GEKO_NEW_mod3_x4= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.05',43,802);
 data_h42_GEKO_NEW_mod3_x5= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.1',43,802);
 data_h42_GEKO_NEW_mod3_x6= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.15',43,802);
 data_h42_GEKO_NEW_mod3_x7= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.2',43,802);
  data_h42_GEKO_NEW_mod3_x8= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.25',43,802);
  data_h42_GEKO_NEW_mod3_x9= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.3',43,802);
  data_h42_GEKO_NEW_mod3_x10= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.35',43,802);
 data_h42_GEKO_NEW_mod3_x11= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.4',43,802);
 data_h42_GEKO_NEW_mod3_x12= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.45',43,802);
data_h42_GEKO_NEW_mod3_x13= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new\data\h42_GEKO_NEW_mod3\x=0.5',43,802);
 
%h42_GEKO_NEW_mod3_design_optimal_03
data_h42_GEKO_NEW_mod3_design_optimal_03_x1= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=-0.1',75,834);
 data_h42_GEKO_NEW_mod3_design_optimal_03_x2= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=-0.05',75,834);
  data_h42_GEKO_NEW_mod3_design_optimal_03_x3= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0',75,834);
  data_h42_GEKO_NEW_mod3_design_optimal_03_x4= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.05',75,834);
 data_h42_GEKO_NEW_mod3_design_optimal_03_x5= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.1',75,834);
 data_h42_GEKO_NEW_mod3_design_optimal_03_x6= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.15',75,834);
 data_h42_GEKO_NEW_mod3_design_optimal_03_x7= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.2',75,834);
  data_h42_GEKO_NEW_mod3_design_optimal_03_x8= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.25',75,834);
  data_h42_GEKO_NEW_mod3_design_optimal_03_x9= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.3',75,834);
  data_h42_GEKO_NEW_mod3_design_optimal_03_x10= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.35',75,834);
 data_h42_GEKO_NEW_mod3_design_optimal_03_x11= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.4',75,834);
 data_h42_GEKO_NEW_mod3_design_optimal_03_x12= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.45',75,834);
data_h42_GEKO_NEW_mod3_design_optimal_03_x13= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_1\data\h42_GEKO_NEW_mod3_design_optimal_03\x=0.5',75,834);

%h42_GEKO_NEW_mod3_design_optimal_03_2
h42_GEKO_NEW_mod3_design_optimal_03_2_x1= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=-0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_2_x2= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=-0.05',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_2_x3= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_2_x4= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.05',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_2_x5= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_2_x6= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.15',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_2_x7= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.2',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_2_x8= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.25',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_2_x9= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.3',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_2_x10= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.35',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_2_x11= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.4',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_2_x12= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.45',75,834);
h42_GEKO_NEW_mod3_design_optimal_03_2_x13= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_2\x=0.5',75,834);

%h42_GEKO_NEW_mod3_design_optimal_03_3
h42_GEKO_NEW_mod3_design_optimal_03_3_x1= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=-0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_3_x2= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=-0.05',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_3_x3= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_3_x4= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.05',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_3_x5= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_3_x6= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.15',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_3_x7= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.2',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_3_x8= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.25',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_3_x9= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.3',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_3_x10= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.35',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_3_x11= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.4',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_3_x12= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.45',75,834);
h42_GEKO_NEW_mod3_design_optimal_03_3_x13= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_3\x=0.5',75,834);


%h42_GEKO_NEW_mod3_design_optimal_03_4
h42_GEKO_NEW_mod3_design_optimal_03_4_x1= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=-0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_4_x2= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=-0.05',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_4_x3= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_4_x4= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.05',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_4_x5= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_4_x6= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.15',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_4_x7= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.2',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_4_x8= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.25',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_4_x9= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.3',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_4_x10= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.35',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_4_x11= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.4',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_4_x12= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.45',75,834);
h42_GEKO_NEW_mod3_design_optimal_03_4_x13= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_4\x=0.5',75,834);


%h42_GEKO_NEW_mod3_design_optimal_03_5
h42_GEKO_NEW_mod3_design_optimal_03_5_x1= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=-0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_5_x2= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=-0.05',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_5_x3= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_5_x4= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.05',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_5_x5= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.1',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_5_x6= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.15',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_5_x7= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.2',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_5_x8= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.25',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_5_x9= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.3',75,834);
  h42_GEKO_NEW_mod3_design_optimal_03_5_x10= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.35',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_5_x11= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.4',75,834);
 h42_GEKO_NEW_mod3_design_optimal_03_5_x12= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.45',75,834);
h42_GEKO_NEW_mod3_design_optimal_03_5_x13= importfile_new('C:\PAPER2_DATA\tian\shujuchuli\adjoint\data_driven\LES\LES_bump_family\h42\before_new_2\data\h42_GEKO_NEW_mod3_design_optimal_03_5\x=0.5',75,834);



 figure(1)
 subplot(2,7,1);
 plot(data_les_x1(:,8),data_les_x1(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x1(:,4),data_h42_GEKO_NEW_mod3_x1(:,2),'b');
hold on
plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x1(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x1(:,2),'g');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x1(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x1(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x1(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x1(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x1(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x1(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x1(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x1(:,2),'m');

xlabel('ux');
ylabel('y');
title('x=-0.1');
axis([-5 25 0 0.16]);

 subplot(2,7,2);
 plot(data_les_x2(:,8),data_les_x2(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x2(:,4),data_h42_GEKO_NEW_mod3_x2(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x2(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x2(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x2(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x2(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x2(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x2(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x2(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x2(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x2(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x2(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=-0.05');
axis([-5 25 0 0.16]);
 subplot(2,7,3);
 plot(data_les_x3(:,8),data_les_x3(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x3(:,4),data_h42_GEKO_NEW_mod3_x3(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x3(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x3(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x3(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x3(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x3(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x3(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x3(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x3(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x3(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x3(:,2),'m');

 
 
 xlabel('ux');
ylabel('y');
title('x=0');
axis([-5 25 0 0.16]);
 subplot(2,7,4);
 plot(data_les_x4(:,8),data_les_x4(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x4(:,4),data_h42_GEKO_NEW_mod3_x4(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x4(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x4(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x4(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x4(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x4(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x4(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x4(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x4(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x4(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x4(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.05');
axis([-5 25 0 0.16]);
 subplot(2,7,5);
 plot(data_les_x5(:,8),data_les_x5(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x5(:,4),data_h42_GEKO_NEW_mod3_x5(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x5(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x5(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x5(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x5(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x5(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x5(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x5(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x5(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x5(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x5(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.1');
axis([-5 25 0 0.16]);
 subplot(2,7,6);
 plot(data_les_x6(:,8),data_les_x6(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x6(:,4),data_h42_GEKO_NEW_mod3_x6(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x6(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x6(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x6(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x6(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x6(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x6(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x6(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x6(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x6(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x6(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.15');
axis([-5 25 0 0.16]);
 subplot(2,7,7);
 plot(data_les_x7(:,8),data_les_x7(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x7(:,4),data_h42_GEKO_NEW_mod3_x7(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x7(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x7(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x7(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x7(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x7(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x7(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x7(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x7(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x7(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x7(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.2');
axis([-5 25 0 0.16]);
 subplot(2,7,8);
 plot(data_les_x8(:,8),data_les_x8(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x8(:,4),data_h42_GEKO_NEW_mod3_x8(:,2),'b');
  hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x8(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x8(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x8(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x8(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x8(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x8(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x8(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x8(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x8(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x8(:,2),'m');

 
 xlabel('ux');
ylabel('y');
title('x=0.25');
axis([-5 25 0 0.16]);
 subplot(2,7,9);
 plot(data_les_x9(:,8),data_les_x9(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x9(:,4),data_h42_GEKO_NEW_mod3_x9(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x9(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x9(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x9(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x9(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x9(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x9(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x9(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x9(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x9(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x9(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.3');
axis([-5 25 0 0.16]);
 subplot(2,7,10);
 plot(data_les_x10(:,8),data_les_x10(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x10(:,4),data_h42_GEKO_NEW_mod3_x10(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x10(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x10(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x10(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x10(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x10(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x10(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x10(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x10(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x10(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x10(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.35');
axis([-5 25 0 0.16]);
 subplot(2,7,11);
 plot(data_les_x11(:,8),data_les_x11(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x11(:,4),data_h42_GEKO_NEW_mod3_x11(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x11(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x11(:,2),'g');
  hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x11(:,4),h42_GEKO_NEW_mod3_design_optimal_03_2_x11(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x11(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x11(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x11(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x11(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x11(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x11(:,2),'m');

 
 xlabel('ux');
ylabel('y');
title('x=0.4');
axis([-5 25 0 0.16]);
 subplot(2,7,12);
 plot(data_les_x12(:,8),data_les_x12(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x12(:,4),data_h42_GEKO_NEW_mod3_x12(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x12(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x12(:,2),'g');
  hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x12(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x12(:,2),'k');
  hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x12(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x12(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x12(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x12(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x12(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x12(:,2),'m');

 
 xlabel('ux');
ylabel('y');
title('x=0.45');
axis([-5 25 0 0.16]);
 subplot(2,7,13);
 plot(data_les_x13(:,8),data_les_x13(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x13(:,4),data_h42_GEKO_NEW_mod3_x13(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x13(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x13(:,2),'g');
  hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x13(:,4),data_h42_GEKO_NEW_mod3_design_optimal_03_x13(:,2),'k');
  hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x13(:,4),h42_GEKO_NEW_mod3_design_optimal_03_3_x13(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x13(:,4),h42_GEKO_NEW_mod3_design_optimal_03_4_x13(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x13(:,4),h42_GEKO_NEW_mod3_design_optimal_03_5_x13(:,2),'m');

 xlabel('ux');
ylabel('y');
title('x=0.5');
legend('les','data-h42-GEKO-NEW-mod3','h42-GEKO-NEW-mod3-design-optimal-03-01','h42-GEKO-NEW-mod3-design-optimal-03-02','h42-GEKO-NEW-mod3-design-optimal-03-03','h42-GEKO-NEW-mod3-design-optimal-03-04','h42-GEKO-NEW-mod3-design-optimal-03-05');
axis([-5 25 0 0.16]);
 

figure(2)
 subplot(2,7,1);
 plot(data_les_x1(:,10),data_les_x1(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x1(:,9),data_h42_GEKO_NEW_mod3_x1(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x1(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x1(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x1(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x1(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x1(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x1(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x1(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x1(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x1(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x1(:,2),'m');

 xlabel('k');
ylabel('y');
title('x=-0.1');
axis([-5 15 0 0.16]);
 subplot(2,7,2);
 plot(data_les_x2(:,10),data_les_x2(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x2(:,9),data_h42_GEKO_NEW_mod3_x2(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x2(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x2(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x2(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x2(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x2(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x2(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x2(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x2(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x2(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x2(:,2),'m');

xlabel('k');
ylabel('y');
title('x=-0.05');
axis([-5 15 0 0.16]);
 subplot(2,7,3);
 plot(data_les_x3(:,10),data_les_x3(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x3(:,9),data_h42_GEKO_NEW_mod3_x3(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x3(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x3(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x3(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x3(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x3(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x3(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x3(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x3(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x3(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x3(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0');
axis([-5 15 0 0.16]);
 subplot(2,7,4);
 plot(data_les_x4(:,10),data_les_x4(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x4(:,9),data_h42_GEKO_NEW_mod3_x4(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x4(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x4(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x4(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x4(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x4(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x4(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x4(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x4(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x4(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x4(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.05');
axis([-5 15 0 0.16]);
 subplot(2,7,5);
 plot(data_les_x5(:,10),data_les_x5(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x5(:,9),data_h42_GEKO_NEW_mod3_x5(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x5(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x5(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x5(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x5(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x5(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x5(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x5(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x5(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x5(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x5(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.1');
axis([-5 15 0 0.16]);
 subplot(2,7,6);
 plot(data_les_x6(:,10),data_les_x6(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x6(:,9),data_h42_GEKO_NEW_mod3_x6(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x6(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x6(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x6(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x6(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x6(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x6(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x6(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x6(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x6(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x6(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.15');
axis([-5 15 0 0.16]);
 subplot(2,7,7);
 plot(data_les_x7(:,10),data_les_x7(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x7(:,9),data_h42_GEKO_NEW_mod3_x7(:,2),'b');
  hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x7(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x7(:,2),'g');
  hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x7(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x7(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x7(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x7(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x7(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x7(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x7(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x7(:,2),'m');
 
xlabel('k');
ylabel('y');
title('x=0.2');
axis([-5 15 0 0.16]);
 subplot(2,7,8);
 plot(data_les_x8(:,10),data_les_x8(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x8(:,9),data_h42_GEKO_NEW_mod3_x8(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x8(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x8(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x8(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x8(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x8(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x8(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x8(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x8(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x8(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x8(:,2),'m');
 
xlabel('k');
ylabel('y');
title('x=0.25');
axis([-5 15 0 0.16]);
 subplot(2,7,9);
 plot(data_les_x9(:,10),data_les_x9(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x9(:,9),data_h42_GEKO_NEW_mod3_x9(:,2),'b');
  hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x9(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x9(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x9(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x9(:,2),'k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x9(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x9(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x9(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x9(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x9(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x9(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.3');
axis([-5 15 0 0.16]);
 subplot(2,7,10);
 plot(data_les_x10(:,10),data_les_x10(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x10(:,9),data_h42_GEKO_NEW_mod3_x10(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x10(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x10(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x10(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x10(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x10(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x10(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x10(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x10(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x10(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x10(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.35');
axis([-5 15 0 0.16]);
 subplot(2,7,11);
 plot(data_les_x11(:,10),data_les_x11(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x11(:,9),data_h42_GEKO_NEW_mod3_x11(:,2),'b');
  hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x11(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x11(:,2),'g');
 hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x11(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x11(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x11(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x11(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x11(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x11(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x11(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x11(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.4');
axis([-5 15 0 0.16]);
 subplot(2,7,12);
 plot(data_les_x12(:,10),data_les_x12(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x12(:,9),data_h42_GEKO_NEW_mod3_x12(:,2),'b');
 hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x12(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x12(:,2),'g');
hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x12(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x12(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x12(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x12(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x12(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x12(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x12(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x12(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.45');
axis([-5 15 0 0.16]);
 subplot(2,7,13);
 plot(data_les_x13(:,10),data_les_x13(:,2),'r');
 hold on
 plot(data_h42_GEKO_NEW_mod3_x13(:,9),data_h42_GEKO_NEW_mod3_x13(:,2),'b');
hold on
 plot(data_h42_GEKO_NEW_mod3_design_optimal_03_x13(:,9),data_h42_GEKO_NEW_mod3_design_optimal_03_x13(:,2),'g');
  hold on
 plot(h42_GEKO_NEW_mod3_design_optimal_03_2_x13(:,9),h42_GEKO_NEW_mod3_design_optimal_03_2_x13(:,2),'k');
 hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_3_x13(:,9),h42_GEKO_NEW_mod3_design_optimal_03_3_x13(:,2),'c');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_4_x13(:,9),h42_GEKO_NEW_mod3_design_optimal_03_4_x13(:,2),':k');
hold on
plot(h42_GEKO_NEW_mod3_design_optimal_03_5_x13(:,9),h42_GEKO_NEW_mod3_design_optimal_03_5_x13(:,2),'m');
 
 xlabel('k');
ylabel('y');
title('x=0.5');
legend('les','data-h42-GEKO-NEW-mod3','h42-GEKO-NEW-mod3-design-optimal-03-01','h42-GEKO-NEW-mod3-design-optimal-03-02','h42-GEKO-NEW-mod3-design-optimal-03-03','h42-GEKO-NEW-mod3-design-optimal-03-04','h42-GEKO-NEW-mod3-design-optimal-03-05');
axis([-5 15 0 0.16]);
%% ==================== Figure(3)/(4): 拼成一张 + 画 h42 bump ====================

%% ==================== Figure(3)/(4): 拼成一张（按你最终公式）====================

C = 0.305;   % chord length (m)

% ===== 用 LES 的全局最大值作为参考 =====
% LES: u 在第8列，k 在第10列（按你现有代码）
umax = max([ ...
    max(data_les_x1(:,8)),  max(data_les_x2(:,8)),  max(data_les_x3(:,8)),  max(data_les_x4(:,8)),  ...
    max(data_les_x5(:,8)),  max(data_les_x6(:,8)),  max(data_les_x7(:,8)),  max(data_les_x8(:,8)),  ...
    max(data_les_x9(:,8)),  max(data_les_x10(:,8)), max(data_les_x11(:,8)), max(data_les_x12(:,8)), ...
    max(data_les_x13(:,8)) ...
]);

kmax = max([ ...
    max(data_les_x1(:,10)),  max(data_les_x2(:,10)),  max(data_les_x3(:,10)),  max(data_les_x4(:,10)),  ...
    max(data_les_x5(:,10)),  max(data_les_x6(:,10)),  max(data_les_x7(:,10)),  max(data_les_x8(:,10)),  ...
    max(data_les_x9(:,10)),  max(data_les_x10(:,10)), max(data_les_x11(:,10)), max(data_les_x12(:,10)), ...
    max(data_les_x13(:,10)) ...
]);

Uref = umax;   % 参考速度（LES 最大值）
kref = kmax;   % 参考k（LES 最大值）

fprintf('[Ref] Uref=umax=%.6f, kref=kmax=%.6f\n', Uref, kref);
% 13 个剖面位置（文件名对应的 x/c，用作 fallback）
xPos = [-0.1 -0.05 0 0.05 0.1 0.15 0.2 0.25 0.3 0.35 0.4 0.45 0.5];
nPos = numel(xPos);
% 你要画哪些剖面（按 x1..x13 编号）
 

% 列号（按你原来的）
YCOL_LES  = 2;   UCOL_LES  = 8;   KCOL_LES  = 10;
YCOL_RANS = 2;   UCOL_RANS = 4;   KCOL_RANS = 9;

% x 列（物理 x，单位 m）——如果你文件里 x 不是第1列，改这里
XCOL_LES  = 1;
XCOL_RANS = 1;

% ----- bump：h42 circular arc in (x/c,y/c) -----
%% ===== 从 .tin 读取 bump 几何（可能不止一个 bump）=====
tinFile = 'to_stl_temp2.tin';   % 改成你的路径
yTol_m  = 1e-6;

% 读全部 bump（所有 family，所有段）
[plotBump, bumpsTbl, bumps] = readBumpFromTetin(tinFile, 'ALL', yTol_m);

disp(bumpsTbl);  % 看看到底读到多少段 bump

% ====== 画图只画 h42：优先选 h 最接近 42mm 的 bump ======
targetHmm = 42.0;
[~, idxPlot] = min(abs([bumps.hmm] - targetHmm));
plotBump = bumps(idxPlot);

fprintf('[Plot bump] id=%d family=%s C=%.6f h=%.3fmm h/C=%.6f xStart=%.6g\n', ...
    plotBump.id, plotBump.family, plotBump.C, plotBump.hmm, plotBump.h0, plotBump.xStart);

% 用选中的 bump 更新 chord 和 xShift（保证 x/c 一致）
C      = plotBump.C;
xShift = plotBump.xStart;

% 画图用的 bump 曲线（x/c,y/c）
xB = plotBump.xc;
yB = plotBump.yc;

% ====== 其他 bump 不画，但全部导出 ======
outDir = fullfile(pwd, '_csv_export_h42');
if ~exist(outDir,'dir'); mkdir(outDir); end

% bump 汇总
writetable(bumpsTbl, fullfile(outDir, 'bump_summary_all.csv'));

% 每个 bump 一份曲线点 CSV（x/c,y/c 以及米单位）
for ib = 1:numel(bumps)
    b = bumps(ib);
    x_m = b.xStart + b.xc(:) * b.C;
    y_m = b.yc(:) * b.C;

    T = table(b.xc(:), b.yc(:), x_m(:), y_m(:), ...
        'VariableNames', {'x_c','y_c','x_m','y_m'});

    % 文件名带上 family 和高度，方便区分
    f = sprintf('bump_%02d_%s_h%.2fmm_xy.csv', b.id, b.family, b.hmm);
    writetable(T, fullfile(outDir, f));
end
%% =====
xLim = [-0.35 1.8];
yLim = [0 0.50];

%yLim = [0 max(plotBump.yc)*1.2];



% ----- 打包数据（用你已读入的变量名） -----
les  = cell(1,nPos); mod3 = cell(1,nPos);
opt1 = cell(1,nPos); opt2 = cell(1,nPos); opt3 = cell(1,nPos); opt4 = cell(1,nPos); opt5 = cell(1,nPos);

for i = 1:nPos
    % ---- 小改：先检查变量是否存在（否则 eval 必炸）----
    if ~exist(sprintf('data_les_x%d',i),'var')
        error('data_les_x%d 不存在：请先运行上面的 importfile_les_new/importfile_new 读数据部分，再运行拼图部分。', i);
    end
    les{i}  = eval(sprintf('data_les_x%d',i));
    mod3{i} = eval(sprintf('data_h42_GEKO_NEW_mod3_x%d',i));
    opt1{i} = eval(sprintf('data_h42_GEKO_NEW_mod3_design_optimal_03_x%d',i));
    opt2{i} = eval(sprintf('h42_GEKO_NEW_mod3_design_optimal_03_2_x%d',i));
    opt3{i} = eval(sprintf('h42_GEKO_NEW_mod3_design_optimal_03_3_x%d',i));
    opt4{i} = eval(sprintf('h42_GEKO_NEW_mod3_design_optimal_03_4_x%d',i));
    opt5{i} = eval(sprintf('h42_GEKO_NEW_mod3_design_optimal_03_5_x%d',i));
end

% ----- 返回 x/c：优先用数据里的物理 x 列（m）→ 除以 C；否则用文件名 xPos(i) -----
tol = 1e-5; % 判断“x列是否为常数列”的容差
getXc = @(A,xcol,xi) ...
    ( ~isempty(xcol) && size(A,2) >= xcol && std(A(:,xcol)) < tol ) * ( mean(A(:,xcol)) / C ) + ...
    ( isempty(xcol) || size(A,2) < xcol || std(A(:,xcol)) >= tol ) * xi;

%% ================= Figure(3): u 拼图  x/c + (u/Uref)/10 ; y/c = y/C =================
figure(3); clf; hold on; box on;
plot(xB, yB, 'g', 'LineWidth', 2.0);

hLeg(1)=plot(nan,nan,'r'); hLeg(2)=plot(nan,nan,'b'); hLeg(3)=plot(nan,nan,'g');
hLeg(4)=plot(nan,nan,'k'); hLeg(5)=plot(nan,nan,'c'); hLeg(6)=plot(nan,nan,':k'); hLeg(7)=plot(nan,nan,'m');

for i = 1:nPos
    xi = xPos(i);

    % LES
    x0c = getXc(les{i}, XCOL_LES, xi);
    yc  = les{i}(:,YCOL_LES) / C;
    plot(x0c + (les{i}(:,UCOL_LES)./Uref)/10, yc, 'r');

    % mod3
    x0c = getXc(mod3{i}, XCOL_RANS, xi);
    yc  = mod3{i}(:,YCOL_RANS) / C;
    plot(x0c + (mod3{i}(:,UCOL_RANS)./Uref)/10, yc, 'b');

    % opt1..opt5
    x0c = getXc(opt1{i}, XCOL_RANS, xi); plot(x0c + (opt1{i}(:,UCOL_RANS)./Uref)/10, opt1{i}(:,YCOL_RANS)/C, 'g');
    x0c = getXc(opt2{i}, XCOL_RANS, xi); plot(x0c + (opt2{i}(:,UCOL_RANS)./Uref)/10, opt2{i}(:,YCOL_RANS)/C, 'k');
    x0c = getXc(opt3{i}, XCOL_RANS, xi); plot(x0c + (opt3{i}(:,UCOL_RANS)./Uref)/10, opt3{i}(:,YCOL_RANS)/C, 'c');
    x0c = getXc(opt4{i}, XCOL_RANS, xi); plot(x0c + (opt4{i}(:,UCOL_RANS)./Uref)/10, opt4{i}(:,YCOL_RANS)/C, ':k');
    x0c = getXc(opt5{i}, XCOL_RANS, xi); plot(x0c + (opt5{i}(:,UCOL_RANS)./Uref)/10, opt5{i}(:,YCOL_RANS)/C, 'm');
end

axis([xLim yLim]);
xlabel('x/c + (u/U_{ref})/10');
ylabel('y/c');
title('h42: u profiles (y/C, x/C + u/Uref/10)');
legend(hLeg, {'LES','GEKO-mod3','opt-01','opt-02','opt-03','opt-04','opt-05'}, ...
    'Location','northoutside','Orientation','horizontal');

%% ================= Figure(4): k 拼图  x/c + (k/kref)/10 ; y/c = y/C =================
figure(4); clf; hold on; box on;
plot(xB, yB, 'g', 'LineWidth', 2.0);

hLeg2(1)=plot(nan,nan,'r'); hLeg2(2)=plot(nan,nan,'b'); hLeg2(3)=plot(nan,nan,'g');
hLeg2(4)=plot(nan,nan,'k'); hLeg2(5)=plot(nan,nan,'c'); hLeg2(6)=plot(nan,nan,':k'); hLeg2(7)=plot(nan,nan,'m');

for i = 1:nPos
    xi = xPos(i);

    % LES
    x0c = getXc(les{i}, XCOL_LES, xi);
    yc  = les{i}(:,YCOL_LES) / C;
    plot(x0c + (les{i}(:,KCOL_LES)./kref)/10, yc, 'r');

    % mod3
    x0c = getXc(mod3{i}, XCOL_RANS, xi);
    yc  = mod3{i}(:,YCOL_RANS) / C;
    plot(x0c + (mod3{i}(:,KCOL_RANS)./kref)/10, yc, 'b');

    % opt1..opt5
    x0c = getXc(opt1{i}, XCOL_RANS, xi); plot(x0c + (opt1{i}(:,KCOL_RANS)./kref)/10, opt1{i}(:,YCOL_RANS)/C, 'g');
    x0c = getXc(opt2{i}, XCOL_RANS, xi); plot(x0c + (opt2{i}(:,KCOL_RANS)./kref)/10, opt2{i}(:,YCOL_RANS)/C, 'k');
    x0c = getXc(opt3{i}, XCOL_RANS, xi); plot(x0c + (opt3{i}(:,KCOL_RANS)./kref)/10, opt3{i}(:,YCOL_RANS)/C, 'c');
    x0c = getXc(opt4{i}, XCOL_RANS, xi); plot(x0c + (opt4{i}(:,KCOL_RANS)./kref)/10, opt4{i}(:,YCOL_RANS)/C, ':k');
    x0c = getXc(opt5{i}, XCOL_RANS, xi); plot(x0c + (opt5{i}(:,KCOL_RANS)./kref)/10, opt5{i}(:,YCOL_RANS)/C, 'm');
end

axis([xLim yLim]);
xlabel('x/c + (k/k_{ref})/10');
ylabel('y/c');
title(sprintf('h42: k profiles (y/C, x/C + k/kref/10), kref=%g', kref));
legend(hLeg2, {'LES','GEKO-mod3','opt-01','opt-02','opt-03','opt-04','opt-05'}, ...
    'Location','northoutside','Orientation','horizontal');
%% ==================== CSV Export: raw + normalized + Fig3/Fig4 coords ====================
% 输出目录
outDir = fullfile(pwd, '_csv_export_h42');
if ~exist(outDir,'dir'); mkdir(outDir); end

% 是否导出“原始矩阵全部列”（每个剖面每个case一份 raw_full.csv）
EXPORT_FULL_MATRIX = true;

% 记录参考值（Uref/kref/C）
refTbl = table(C, Uref, kref, umax, kmax);
writetable(refTbl, fullfile(outDir, 'ref_values.csv'));

% ---- bump 导出：xB,yB 是 x/c,y/c；同时给出米单位 ----
bumpTbl = table( ...
    xB(:), yB(:), ...
    (xB(:)*C), (yB(:)*C), ...
    'VariableNames', {'x_c','y_c','x_m','y_m'} ...
);
writetable(bumpTbl, fullfile(outDir, 'bump_xy.csv'));

% ---- 小工具：把原始矩阵 A 导出为 raw_full（列名 col1..colN）----
makeRawFullTable = @(A) array2table(A, ...
    'VariableNames', arrayfun(@(j)sprintf('col%d',j), 1:size(A,2), 'UniformOutput', false));

% ---- 统一把所有 case 组织起来，循环导出 ----
caseNames = {'LES','GEKO_mod3','opt01','opt02','opt03','opt04','opt05'};
caseCells = {les,  mod3,      opt1,   opt2,   opt3,   opt4,   opt5};

% 每个 case 对应列号（LES vs RANS）
YCOLS = [YCOL_LES,  YCOL_RANS, YCOL_RANS, YCOL_RANS, YCOL_RANS, YCOL_RANS, YCOL_RANS];
UCOLS = [UCOL_LES,  UCOL_RANS, UCOL_RANS, UCOL_RANS, UCOL_RANS, UCOL_RANS, UCOL_RANS];
KCOLS = [KCOL_LES,  KCOL_RANS, KCOL_RANS, KCOL_RANS, KCOL_RANS, KCOL_RANS, KCOL_RANS];
XCOLS = [XCOL_LES,  XCOL_RANS, XCOL_RANS, XCOL_RANS, XCOL_RANS, XCOL_RANS, XCOL_RANS];

% 为了同时满足“每个剖面单独文件”+“全局汇总文件”，两种都导出
allRows = cell(1, numel(caseNames));
for cidx = 1:numel(caseNames)
    allRows{cidx} = table(); % 汇总表
end

for i = 1:nPos
    xi = xPos(i); % 文件名/剖面位置的 x/c（fallback）
    
    for cidx = 1:numel(caseNames)
        A = caseCells{cidx}{i};
        cname = caseNames{cidx};
        
        % --- 安全检查列是否够 ---
        if size(A,2) < max([YCOLS(cidx), UCOLS(cidx), KCOLS(cidx)])
            error('Export error: %s at profile i=%d columns not enough (size=%d).', cname, i, size(A,2));
        end
        
        % --- 取原始 y,u,k ---
        y_raw = A(:, YCOLS(cidx));
        u_raw = A(:, UCOLS(cidx));
        k_raw = A(:, KCOLS(cidx));
        
        % --- 归一化 ---
        y_c   = y_raw / C;
        u_norm = u_raw / Uref;
        k_norm = k_raw / kref;
        
        % --- x 位置：优先用“常数 x 列”算 x/c，否则用 xi ---
        xloc_c = getXc(A, XCOLS(cidx), xi);     % 单个标量（x/c）
        xloc_m = xloc_c * C;
        
        % --- 原始 x 列（如果存在就导出；不存在就用 xloc_m 填充） ---
        if ~isempty(XCOLS(cidx)) && size(A,2) >= XCOLS(cidx)
            x_raw = A(:, XCOLS(cidx));
        else
            x_raw = xloc_m * ones(size(y_raw));
        end
        x_c_raw = x_raw / C;
        
        % --- Fig(3)/(4) 的横纵坐标（完全按你画图公式） ---
        x_fig3 = xloc_c + (u_norm)/10;  % x/c + (u/Uref)/10
        y_fig3 = y_c;                  % y/c
        
        x_fig4 = xloc_c + (k_norm)/10; % x/c + (k/kref)/10
        y_fig4 = y_c;                  % y/c
        
        % --- 组装导出表（每行对应一个 y 点） ---
        n = size(A,1);
        T = table( ...
            repmat(i,n,1), repmat(xi,n,1), repmat({cname},n,1), ...
            repmat(xloc_c,n,1), repmat(xloc_m,n,1), ...
            x_raw, x_c_raw, ...
            y_raw, y_c, ...
            u_raw, u_norm, ...
            k_raw, k_norm, ...
            x_fig3, y_fig3, ...
            x_fig4, y_fig4, ...
            'VariableNames', { ...
                'posIndex','xPos_file_xc','caseName', ...
                'xloc_c','xloc_m', ...
                'x_raw','x_c_raw', ...
                'y_raw','y_c', ...
                'u_raw','u_over_Uref', ...
                'k_raw','k_over_kref', ...
                'x_fig3','y_fig3', ...
                'x_fig4','y_fig4' ...
            } ...
        );
        
        % --- 1) 每个剖面单独导出：plot_coords ---
        f1 = sprintf('profile_%02d_xc_%+.2f_%s_plotcoords.csv', i, xi, cname);
        writetable(T, fullfile(outDir, f1));
        
        % --- 2) 汇总到全局表（每个 case 一份） ---
        allRows{cidx} = [allRows{cidx}; T]; %#ok<AGROW>
        
        % --- 3) 可选：导出原始矩阵全部列 ---
        if EXPORT_FULL_MATRIX
            rawFull = makeRawFullTable(A);
            f2 = sprintf('profile_%02d_xc_%+.2f_%s_raw_full.csv', i, xi, cname);
            writetable(rawFull, fullfile(outDir, f2));
        end
    end
end

% ---- 最后：每个 case 输出一份总表（含 Fig3/Fig4 坐标 + 原始/归一化）----
for cidx = 1:numel(caseNames)
    cname = caseNames{cidx};
    fAll = sprintf('%s_ALL_profiles_plotcoords.csv', cname);
    writetable(allRows{cidx}, fullfile(outDir, fAll));
end

fprintf('[CSV Export] Done. Output folder: %s\n', outDir);

%% ==================== Region Error Metrics vs LES (u,k) ====================
% 你自己定义区域：建议用无量纲 (x/c, y/c)
regionXc = [0.78 1.8];   % 例如：x/c 范围
regionYc = [0.00 0.1];   % 例如：y/c 范围

% 是否做“区域面积加权”（x 方向 + y 方向用梯形权重）
USE_WEIGHT = true;

% 需要评估的 case（LES 自己不算）
evalCaseNames = {'GEKO-mod3','opt-01','opt-02','opt-03','opt-04','opt-05'};
evalCaseCells = {mod3,        opt1,     opt2,     opt3,     opt4,     opt5};

% 输出目录（沿用你前面 outDir，也可以改）
outDir_metrics = fullfile(outDir, '_region_metrics');
if ~exist(outDir_metrics,'dir'); mkdir(outDir_metrics); end

% 计算并汇总
metricsU = table();
metricsK = table();

for ic = 1:numel(evalCaseNames)
    cname = evalCaseNames{ic};
    modelCell = evalCaseCells{ic};

    [metU, metK, tblU, tblK] = computeRegionMetricsVsLES( ...
        les, modelCell, cname, ...
        regionXc, regionYc, USE_WEIGHT, ...
        C, Uref, kref, xPos, getXc, ...
        XCOL_LES, YCOL_LES, UCOL_LES, KCOL_LES, ...
        XCOL_RANS, YCOL_RANS, UCOL_RANS, KCOL_RANS );

    metricsU = [metricsU; metU]; %#ok<AGROW>
    metricsK = [metricsK; metK]; %#ok<AGROW>

    % 可选：导出区域内每个点的对比与误差（u/k 分开）
    writetable(tblU, fullfile(outDir_metrics, sprintf('%s_region_points_u.csv', cname)));
    writetable(tblK, fullfile(outDir_metrics, sprintf('%s_region_points_k.csv', cname)));
end

% 导出指标汇总
writetable(metricsU, fullfile(outDir_metrics, 'region_metrics_u.csv'));
writetable(metricsK, fullfile(outDir_metrics, 'region_metrics_k.csv'));

% 也把区域参数写一下，避免后续忘记
regionInfo = table(regionXc(1),regionXc(2),regionYc(1),regionYc(2),USE_WEIGHT, ...
    'VariableNames',{'x_c_min','x_c_max','y_c_min','y_c_max','use_weight'});
writetable(regionInfo, fullfile(outDir_metrics, 'region_definition.csv'));

fprintf('[Region Metrics] Done. Output folder: %s\n', outDir_metrics);
%% ==================== Origin-ready CSV Export (XYXY) ====================
% 目标：只导出 2 个文件，Origin 直接按 XY 对画多曲线
%  - origin_fig3_u_XYXY.csv  -> Figure(3) 的 x = x/c + (u/Uref)/10, y = y/c
%  - origin_fig4_k_XYXY.csv  -> Figure(4) 的 x = x/c + (k/kref)/10, y = y/c
% 另外导出一个 meta：origin_curve_meta.csv（每条曲线对应哪个 case/profile）

outDir = fullfile(pwd, '_csv_export_h42');
if ~exist(outDir,'dir'); mkdir(outDir); end

% 你要导出的 case（顺序就是 Origin 里曲线顺序）
caseNames_plot = {'BUMP','LES','GEKO-mod3','opt-01','opt-02','opt-03','opt-04','opt-05'};
caseCells_plot = {[],     les,  mod3,      opt1,    opt2,    opt3,    opt4,    opt5};

% 每个 case 对应列号（BUMP 不需要）
YCOLS = [nan, YCOL_LES,  YCOL_RANS, YCOL_RANS, YCOL_RANS, YCOL_RANS, YCOL_RANS, YCOL_RANS];
UCOLS = [nan, UCOL_LES,  UCOL_RANS, UCOL_RANS, UCOL_RANS, UCOL_RANS, UCOL_RANS, UCOL_RANS];
KCOLS = [nan, KCOL_LES,  KCOL_RANS, KCOL_RANS, KCOL_RANS, KCOL_RANS, KCOL_RANS, KCOL_RANS];
XCOLS = [nan, XCOL_LES,  XCOL_RANS, XCOL_RANS, XCOL_RANS, XCOL_RANS, XCOL_RANS, XCOL_RANS];

% --- 收集所有曲线（Fig3/Fig4）为 XY 对 ---
X_u = {}; Y_u = {};
X_k = {}; Y_k = {};
meta = table();

curveId = 0;

% 0) 先把 bump 当成一条曲线（x=x/c, y=y/c）
curveId = curveId + 1;
X_u{curveId,1} = xB(:);
Y_u{curveId,1} = yB(:);
X_k{curveId,1} = xB(:);
Y_k{curveId,1} = yB(:);
meta = [meta; makeMetaRow(curveId, 'BUMP', 0, NaN, 'bump')]; %#ok<AGROW>

% 1) 再把所有 profile × case 都加进去
nPos = numel(xPos);

for i = 1:nPos
    xi = xPos(i);

    for cidx = 2:numel(caseNames_plot)   % 从 2 开始：跳过 BUMP
        cname = caseNames_plot{cidx};
        A = caseCells_plot{cidx}{i};

        % y/c
        y_raw = A(:, YCOLS(cidx));
        y_c   = y_raw / C;

        % xloc_c：优先用常数 x 列，否则 fallback 到文件名 xi
        xloc_c = getXc(A, XCOLS(cidx), xi);

        % Fig3: x = x/c + (u/Uref)/10
        u_raw = A(:, UCOLS(cidx));
        x_fig3 = xloc_c + (u_raw./Uref)/10;

        % Fig4: x = x/c + (k/kref)/10
        k_raw = A(:, KCOLS(cidx));
        x_fig4 = xloc_c + (k_raw./kref)/10;

        curveId = curveId + 1;

        X_u{curveId,1} = x_fig3(:);
        Y_u{curveId,1} = y_c(:);

        X_k{curveId,1} = x_fig4(:);
        Y_k{curveId,1} = y_c(:);

        % meta（给 legend/追溯用）
        label = sprintf('%s_xc=%+.2f_pos%02d', cname, xloc_c, i);
        meta = [meta; makeMetaRow(curveId, cname, i, xloc_c, label)]; %#ok<AGROW>
    end
end

% --- 写出 Origin 喜欢的“XYXY…”格式：X001,Y001,X002,Y002,...  ---
writeOriginXYXY(fullfile(outDir,'origin_fig3_u_XYXY.csv'), X_u, Y_u);
writeOriginXYXY(fullfile(outDir,'origin_fig4_k_XYXY.csv'), X_k, Y_k);

% meta 输出
writetable(meta, fullfile(outDir,'origin_curve_meta.csv'));

fprintf('[Origin Export] Done: %s\n', outDir);

%% ======= 本段用到的小函数：放到脚本末尾（文件最后）=======




%% ==================== Origin-ready metrics (region summary) ====================
% 1) 宽表（每行一个case，列是指标）——Origin 做柱状图很爽
writetable(metricsU, fullfile(outDir_metrics, 'origin_region_metrics_u_wide.csv'));
writetable(metricsK, fullfile(outDir_metrics, 'origin_region_metrics_k_wide.csv'));

% 2) 长表（caseName,var,metric,value）——Origin 做分组/Facets 很爽
originLongU = metricsWideToLong(metricsU);
originLongK = metricsWideToLong(metricsK);
writetable(originLongU, fullfile(outDir_metrics, 'origin_region_metrics_u_long.csv'));
writetable(originLongK, fullfile(outDir_metrics, 'origin_region_metrics_k_long.csv'));

%% ==================== Publication Figures: 4 panels (full + zoom) ====================
% 说明：
% Fig(5): u 全域美化版（对应原 Figure(3)）
% Fig(6): k 全域美化版（对应原 Figure(4)）
% Fig(7): u 背风坡局部放大（axis 用 regionXc/regionYc）
% Fig(8): k 背风坡局部放大（axis 用 regionXc/regionYc）

% ---------- 论文级图例文字 ----------
legLabels = { ...
    'LES', ...
    'GEKO-Default', ...
    'opt-u_x', ...
    'opt-u_x,u_y', ...
    'opt-|U|', ...
    'opt-k', ...
    'opt-p' ...
};

% Unified case container used by the plotting helpers.
caseCells_pub = {les, mod3, opt1, opt2, opt3, opt4, opt5};

% ---------- 论文级线型/颜色/线宽 ----------
% ---------- 论文级线型/颜色/线宽（Scheme B: colorblind-friendly, nicer） ----------
styles = cell(1, 8);

% bump（绿色，稍粗）
styles{1} = struct('Color',[0.00 0.60 0.00], 'LineWidth',2.2, 'LineStyle','-');

% LES（红色）
styles{2} = struct('Color',[0.85 0.10 0.10], 'LineWidth',1.9, 'LineStyle','-');

% GEKO-Default（蓝色）
styles{3} = struct('Color',[0.00 0.45 0.74], 'LineWidth',1.9, 'LineStyle','-');

% opt-u_x（黄橙）
styles{4} = struct('Color',[0.90 0.62 0.00], 'LineWidth',1.6, 'LineStyle','-');

% opt-u_x,u_y（紫色）
styles{5} = struct('Color',[0.49 0.18 0.56], 'LineWidth',1.6, 'LineStyle','-');

% opt-|U|（青绿 teal，避免与 bump 绿冲突）
styles{6} = struct('Color',[0.00 0.62 0.45], 'LineWidth',1.6, 'LineStyle','-');

% opt-k（粉紫/豆沙 mauve）
styles{7} = struct('Color',[0.80 0.47 0.65], 'LineWidth',1.6, 'LineStyle','-');

% opt-p（深灰虚线，黑白打印也能区分）
styles{8} = struct('Color',[0.35 0.35 0.35], 'LineWidth',1.6, 'LineStyle','-');

skipFull = 2;   % Fig5/6 跳过 x=-0.05 (第2个剖面)
skipZoom = [];  % Fig7/8 不跳过


% ---------- 输出目录（保存论文图） ----------
figDir = fullfile(outDir, '_fig_pub');
if ~exist(figDir,'dir'); mkdir(figDir); end

% ---------- 公共排版参数（论文风格） ----------
fontName = 'Times New Roman';
fontSize = 12;
axesLineW = 1.0;

% ========== Fig(5): u 全域（美化） ==========
figure(5); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);  % 你可按版面改
ax = axes('Parent',gcf); hold(ax,'on');

hLegU = plotPackedProfiles_pub('u', xPos, caseCells_pub, ...
    xB, yB, C, Uref, kref, getXc, XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipFull);

axis([xLim yLim]);
xlabel('x/c + (u/U_{ref})/10', 'FontName',fontName, 'FontSize',fontSize);
ylabel('y/c',               'FontName',fontName, 'FontSize',fontSize);
title('h42: u profiles',    'FontName',fontName, 'FontSize',fontSize);

% 标出放大区域（用你 metrics 的 regionXc/regionYc）
rectangle('Position',[regionXc(1), regionYc(1), diff(regionXc), diff(regionYc)], ...
    'EdgeColor',[0 0 0], 'LineStyle','--', 'LineWidth',1.0);

lg = legend(hLegU, legLabels, 'Location','northoutside', 'Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gca,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid off;
set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig5_u_full_pub.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig5_u_full_pub.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig5_u_full_pub.emf'), '-dmeta');   % ? EMF 矢量
% ========== Fig(6): k 全域（美化） ==========
figure(6); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegK = plotPackedProfiles_pub('k', xPos, caseCells_pub, ...
    xB, yB, C, Uref, kref, getXc, XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipFull);


axis([xLim yLim]);
xlabel('x/c + (k/k_{ref})/10', 'FontName',fontName, 'FontSize',fontSize);
ylabel('y/c',                 'FontName',fontName, 'FontSize',fontSize);
title('h42: k profiles',      'FontName',fontName, 'FontSize',fontSize);

rectangle('Position',[regionXc(1), regionYc(1), diff(regionXc), diff(regionYc)], ...
    'EdgeColor',[0 0 0], 'LineStyle','--', 'LineWidth',1.0);

lg = legend(hLegK, legLabels, 'Location','northoutside', 'Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gca,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid off;
set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig6_k_full_pub.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig6_k_full_pub.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig6_k_full_pub.emf'), '-dmeta');   % ? EMF 矢量
% ========== Fig(7): u 局部放大（背风坡，使用 regionXc/regionYc） ==========
figure(7); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegU2 = plotPackedProfiles_pub('u', xPos, caseCells_pub, ...
    xB, yB, C, Uref, kref, getXc, XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipZoom);


axis([regionXc regionYc]);   % 放大区域 = 误差求取定义范围
xlabel('x/c + (u/U_{ref})/10', 'FontName',fontName, 'FontSize',fontSize);
ylabel('y/c',               'FontName',fontName, 'FontSize',fontSize);
title('h42: u profiles (zoom on leeward slope region)', 'FontName',fontName, 'FontSize',fontSize);

lg = legend(hLegU2, legLabels, 'Location','northoutside', 'Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gca,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid off;
set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig7_u_zoom_pub.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig7_u_zoom_pub.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig7_u_zoom_pub.emf'), '-dmeta');   % ? EMF 矢量
% ========== Fig(8): k 局部放大（背风坡，使用 regionXc/regionYc） ==========
figure(8); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegK2 = plotPackedProfiles_pub('k', xPos, caseCells_pub, ...
    xB, yB, C, Uref, kref, getXc, XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipZoom);


axis([regionXc regionYc]);
xlabel('x/c + (k/k_{ref})/10', 'FontName',fontName, 'FontSize',fontSize);
ylabel('y/c',                 'FontName',fontName, 'FontSize',fontSize);
title('h42: k profiles (zoom on leeward slope region)', 'FontName',fontName, 'FontSize',fontSize);

lg = legend(hLegK2, legLabels, 'Location','northoutside', 'Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gca,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid off;
set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig8_k_zoom_pub.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig8_k_zoom_pub.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig8_k_zoom_pub.emf'), '-dmeta');   % ? EMF 矢量
fprintf('[Pub Figures] Done. Output folder: %s\n', figDir);

%% ==================== DIMENSIONAL PACKED PROFILES: Fig. 21-24 ====================
% Same calculation as the reference Fig. 21-24.
% Existing Fig. 5-8 remain normalized and unchanged.
%
%   x_plot = x/c + profileScale*u      [u in m/s]
%   x_plot = x/c + profileScale*k      [k in m^2/s^2]
%
% No Uref or kref normalization is used in Fig. 21-24.
% All seven cases use the same dimensional profile scale.

uScale = 0.010;
uBarValue = 10.0;

kScale = 0.010;
kBarValue = 10.0;

xLimDim = [xLim(1), xLim(2)+0.05];

%% ----- Figure 21: u, full-domain packed profiles (dimensional) -----
figure(21); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegUDim = plotPackedProfiles_dimensional_pub('u', xPos, caseCells_pub, ...
    xB, yB, C, getXc, ...
    XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, ...
    UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipFull, uScale);

axis(ax,[xLimDim yLim]);
xlabel(ax,'x/c','FontName',fontName,'FontSize',fontSize);
ylabel(ax,'y/c','FontName',fontName,'FontSize',fontSize);
title(ax,'h42: u profiles (dimensional)','FontName',fontName,'FontSize',fontSize);

rectangle('Parent',ax,'Position',[regionXc(1),regionYc(1),diff(regionXc),diff(regionYc)], ...
    'EdgeColor',[0 0 0],'LineStyle','--','LineWidth',1.0);

set(ax,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid(ax,'off');
addDimensionalScaleBar(ax,uBarValue,uScale,'u','m/s');

lg = legend(ax,hLegUDim,legLabels,'Location','northoutside','Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig21_u_full_dimensional.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig21_u_full_dimensional.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig21_u_full_dimensional.emf'), '-dmeta');

%% ----- Figure 22: u, leeward zoom (dimensional) -----
figure(22); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegUZoomDim = plotPackedProfiles_dimensional_pub('u', xPos, caseCells_pub, ...
    xB, yB, C, getXc, ...
    XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, ...
    UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipZoom, uScale);

axis(ax,[regionXc regionYc]);
xlabel(ax,'x/c','FontName',fontName,'FontSize',fontSize);
ylabel(ax,'y/c','FontName',fontName,'FontSize',fontSize);
title(ax,'h42: u profiles (dimensional, zoom)','FontName',fontName,'FontSize',fontSize);

set(ax,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid(ax,'off');
addDimensionalScaleBar(ax,uBarValue,uScale,'u','m/s');

lg = legend(ax,hLegUZoomDim,legLabels,'Location','northoutside','Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig22_u_zoom_dimensional.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig22_u_zoom_dimensional.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig22_u_zoom_dimensional.emf'), '-dmeta');

%% ----- Figure 23: k, full-domain packed profiles (dimensional) -----
figure(23); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegKDim = plotPackedProfiles_dimensional_pub('k', xPos, caseCells_pub, ...
    xB, yB, C, getXc, ...
    XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, ...
    UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipFull, kScale);

axis(ax,[xLimDim yLim]);
xlabel(ax,'x/c','FontName',fontName,'FontSize',fontSize);
ylabel(ax,'y/c','FontName',fontName,'FontSize',fontSize);
title(ax,'h42: k profiles (dimensional)','FontName',fontName,'FontSize',fontSize);

rectangle('Parent',ax,'Position',[regionXc(1),regionYc(1),diff(regionXc),diff(regionYc)], ...
    'EdgeColor',[0 0 0],'LineStyle','--','LineWidth',1.0);

set(ax,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid(ax,'off');
addDimensionalScaleBar(ax,kBarValue,kScale,'k','m^2/s^2');

lg = legend(ax,hLegKDim,legLabels,'Location','northoutside','Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig23_k_full_dimensional.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig23_k_full_dimensional.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig23_k_full_dimensional.emf'), '-dmeta');

%% ----- Figure 24: k, leeward zoom (dimensional) -----
figure(24); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 10]);
ax = axes('Parent',gcf); hold(ax,'on');

hLegKZoomDim = plotPackedProfiles_dimensional_pub('k', xPos, caseCells_pub, ...
    xB, yB, C, getXc, ...
    XCOL_LES, XCOL_RANS, YCOL_LES, YCOL_RANS, ...
    UCOL_LES, UCOL_RANS, KCOL_LES, KCOL_RANS, ...
    styles, legLabels, skipZoom, kScale);

axis(ax,[regionXc regionYc]);
xlabel(ax,'x/c','FontName',fontName,'FontSize',fontSize);
ylabel(ax,'y/c','FontName',fontName,'FontSize',fontSize);
title(ax,'h42: k profiles (dimensional, zoom)','FontName',fontName,'FontSize',fontSize);

set(ax,'FontName',fontName,'FontSize',fontSize,'LineWidth',axesLineW);
grid(ax,'off');
addDimensionalScaleBar(ax,kBarValue,kScale,'k','m^2/s^2');

lg = legend(ax,hLegKZoomDim,legLabels,'Location','northoutside','Orientation','horizontal');
set(lg,'FontName',fontName,'FontSize',10);

set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig24_k_zoom_dimensional.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig24_k_zoom_dimensional.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig24_k_zoom_dimensional.emf'), '-dmeta');

fprintf('[Dimensional Fig21-24] Done. Output folder: %s\n', figDir);

%% ==================== Metrics Bar Charts (MAE / RMSE / Corr) ====================
% 画两张柱状图：u 和 k
% 指标：MAE, RMSE, Corr（来自 metricsU/metricsK）

% 论文输出目录（沿用你前面 figDir）
if ~exist('figDir','var')
    figDir = fullfile(outDir, '_fig_pub');
    if ~exist(figDir,'dir'); mkdir(figDir); end
end

% --- 模型名字：跟论文 legend 一致 ---
% 你 metrics 里 caseName 可能是：GEKO-mod3, opt-01...opt-05
% 我们映射到论文名字：
nameMapFrom = {'GEKO-mod3','opt-01','opt-02','opt-03','opt-04','opt-05'};
nameMapTo   = {'GEKO-Default','opt-u_x','opt-u_x,u_y','opt-|U|','opt-k','opt-p'};

% 生成绘图用 label（按 metrics 表顺序）
labelsU = mapCaseNames(metricsU.caseName, nameMapFrom, nameMapTo);
labelsK = mapCaseNames(metricsK.caseName, nameMapFrom, nameMapTo);

% 提取数据矩阵：每行一个模型，每列一个指标
Umat = [metricsU.MAE, metricsU.RMSE, metricsU.Corr];
Kmat = [metricsK.MAE, metricsK.RMSE, metricsK.Corr];

% ===== 图 9：u 指标柱状图 =====
figure(9); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 9]);  % 你可调整
hb = bar(Umat); box on;
set(hb(1),'FaceColor',[0.90 0.62 0.00]); % MAE：黄橙
set(hb(2),'FaceColor',[0.49 0.18 0.56]); % RMSE：紫
set(hb(3),'FaceColor',[0.00 0.45 0.74]); % Corr：蓝
% ---- 在柱子上标数值（R2014a兼容）----
addBarValueLabels(hb, 2);   % 2=保留两位小数；想三位就改 3

set(gca,'XTick',1:size(Umat,1));
set(gca,'XTickLabel',labelsU);
rotateXLabels(gca, 25);   % R2014a 兼容旋转

ylabel('Metric value');
title('Region metrics (u): MAE / RMSE / Corr');
legend({'MAE','RMSE','Corr'}, 'Location','northoutside','Orientation','horizontal');

set(gca,'FontName','Times New Roman','FontSize',11,'LineWidth',1.0,'TickDir','out');
grid off;

set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig9_metrics_u_bar.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig9_metrics_u_bar.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig9_u_metric_u_bar.emf'), '-dmeta');   % ? EMF 矢量
% ===== 图 10：k 指标柱状图 =====
figure(10); clf; set(gcf,'Color','w');
set(gcf,'Units','centimeters','Position',[2 2 18 9]);
hb = bar(Kmat); box on;
set(hb(1),'FaceColor',[0.90 0.62 0.00]); % MAE
set(hb(2),'FaceColor',[0.49 0.18 0.56]); % RMSE
set(hb(3),'FaceColor',[0.00 0.45 0.74]); % Corr
% ---- 在柱子上标数值（R2014a兼容）----
addBarValueLabels(hb, 2);   % 2=保留两位小数；想三位就改 3


set(gca,'XTick',1:size(Kmat,1));
set(gca,'XTickLabel',labelsK);
rotateXLabels(gca, 25);

ylabel('Metric value');
title('Region metrics (k): MAE / RMSE / Corr');
legend({'MAE','RMSE','Corr'}, 'Location','northoutside','Orientation','horizontal');

set(gca,'FontName','Times New Roman','FontSize',11,'LineWidth',1.0,'TickDir','out');
grid off;

set(gcf,'PaperPositionMode','auto');
print(gcf, fullfile(figDir,'Fig10_metrics_k_bar.png'), '-dpng','-r1200');
print(gcf, fullfile(figDir,'Fig10_metrics_k_bar.eps'), '-depsc2','-r1200');
print(gcf, fullfile(figDir,'Fig10_metrics_k_bar.emf'), '-dmeta');   % ? EMF 矢量
fprintf('[Metrics Bar] Done. Saved to: %s\n', figDir);

%% ---- 本段用到的小函数（如果你用的是独立函数文件，也可拆出去）----


%% 
% A New Human-Based Metahurestic Optimization Algorithm Based on Mimicking Cooking TrainingA New Human-Based Metahurestic Optimization Algorithm Based on Mimicking Cooking Training
% Scientific Reports
% Eva Trojovská and Mohammad Dehghani
% Department of Mathematics, Faculty of Science, University of Hradec Králové, 50003 Hradec Králové, Czech Republic

% " Optimizer"
%%
clc
clear
close all
%%

%%
Fun_name='F1'; % number of test functions: 'F1' to 'F23'

SearchAgents=30;                      % population members 
Max_iterations=1000;                  % maximum number of iteration
[lowerbound,upperbound,dimension,fitness]=fun_info(Fun_name); % Object function information
[Best_score,Best_pos,CBOA_curve]=CBOA(SearchAgents,Max_iterations,lowerbound,upperbound,dimension,fitness);  % Calculating the solution of the given problem using CBOA 

%%

display(['The best solution obtained by CBOA for ' [num2str(Fun_name)],'  is : ', num2str(Best_pos)]);
display(['The best optimal value of the objective funciton found by CBOA  for ' [num2str(Fun_name)],'  is : ', num2str(Best_score)]);   
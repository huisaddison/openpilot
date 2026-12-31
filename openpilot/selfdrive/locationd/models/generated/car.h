#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_err_fun(double *nom_x, double *delta_x, double *out_3711392211399039555);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_4383414768543960230);
void car_H_mod_fun(double *state, double *out_6877677423657120165);
void car_f_fun(double *state, double dt, double *out_7472057070603891242);
void car_F_fun(double *state, double dt, double *out_3909757139895876372);
void car_h_25(double *state, double *unused, double *out_1502788877231974627);
void car_H_25(double *state, double *unused, double *out_2315510802255117072);
void car_h_24(double *state, double *unused, double *out_9083939432778313796);
void car_H_24(double *state, double *unused, double *out_4488160401260616638);
void car_h_30(double *state, double *unused, double *out_8304077719759035105);
void car_H_30(double *state, double *unused, double *out_202822156252131555);
void car_h_26(double *state, double *unused, double *out_3302404452098189460);
void car_H_26(double *state, double *unused, double *out_989015167505683529);
void car_h_27(double *state, double *unused, double *out_4315340980501828010);
void car_H_27(double *state, double *unused, double *out_2426416227436074772);
void car_h_29(double *state, double *unused, double *out_2048252997799987851);
void car_H_29(double *state, double *unused, double *out_713053500566523739);
void car_h_28(double *state, double *unused, double *out_686332287159017635);
void car_H_28(double *state, double *unused, double *out_4369345516503006835);
void car_h_31(double *state, double *unused, double *out_1777982939516480516);
void car_H_31(double *state, double *unused, double *out_2284864840378156644);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}
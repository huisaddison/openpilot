#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_2609966673767282062);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_7508303392177348359);
void pose_H_mod_fun(double *state, double *out_4775969128390392214);
void pose_f_fun(double *state, double dt, double *out_2884598594574041275);
void pose_F_fun(double *state, double dt, double *out_2807545809632857919);
void pose_h_4(double *state, double *unused, double *out_7891836014386280533);
void pose_H_4(double *state, double *unused, double *out_4168392537667429128);
void pose_h_10(double *state, double *unused, double *out_2167011199429546167);
void pose_H_10(double *state, double *unused, double *out_1658118238152752437);
void pose_h_13(double *state, double *unused, double *out_5830852475791796750);
void pose_H_13(double *state, double *unused, double *out_956118712335096327);
void pose_h_14(double *state, double *unused, double *out_2901505810545585265);
void pose_H_14(double *state, double *unused, double *out_205151681327944599);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}
%% =====================================================================
%  Series  L - C - SW  circuit, DC source VIN, switch driven by a
%  CONTROL VOLTAGE input  (Vctrl = 3 V -> ON,  Vctrl = 0 V -> OFF)
%  ---------------------------------------------------------------------
%        +---[ SW ]---[ L ]---+         SW closed while Vctrl(t) is HIGH
%        |        ^           |
%      (VIN=3V) Vctrl       [ C ]  --> Vc
%        |                    |
%        +--------------------+ GND
%
%  Control profile:  Vctrl = 3 V on [t1, t2], else 0 V
%      t1 = 1/(2*flc) (half period),  t2 = 1/flc (full period)
%  Colors:  VIN -> blue   Vc -> green   i_L -> dark red   SW ctrl -> dark yellow
%% =====================================================================

clear; clc; close all;

%% ---- Colors --------------------------------------------------------
col_VIN  = [0.082 0.396 0.753];   % blue        (#1565C0)
col_Vc   = [0.173 0.627 0.173];   % green       (#2ca02c)
col_iL   = [0.545 0.000 0.000];   % dark red    (#8B0000)
col_ctrl = [0.722 0.525 0.043];   % dark yellow (#B8860B)

%% ---- Parameters ----------------------------------------------------
VIN = 3;        % DC source voltage   [V]
L   = 1e-3;     % inductance (1 mH)   [H]
C   = 1e-6;     % capacitance (1 uF)  [F]

%% ---- Resonant frequency & switching instants -----------------------
flc = 1/(2*pi*sqrt(L*C));
T   = 1/flc;  t1 = 1/(2*flc);  t2 = 1/flc;
fprintf('flc = %.2f Hz, T = %.2f us, ON %.2f us, OFF %.2f us\n', ...
        flc, T*1e6, t1*1e6, t2*1e6);

%% ---- Control voltage and gate --------------------------------------
Vctrl  = @(t) 3*((t>=t1) & (t<=t2));   % 3 V on, 0 V off
closed = @(t) Vctrl(t) > 1.5;

%% ---- ODE:  x = [iL ; Vc] -------------------------------------------
odefun = @(t,x) [ closed(t).*(VIN - x(2))/L ; x(1)/C ];
opts   = odeset('RelTol',1e-9,'AbsTol',1e-12,'MaxStep',T/4000);
[t,x]  = ode45(odefun, linspace(0,1.5*T,6000), [0;0], opts);
iL = x(:,1);  Vc = x(:,2);
Vc_in = Vctrl(t);  Vsrc = VIN*ones(size(t));

%% ---- 3 stacked panels ----------------------------------------------
tu = t*1e6;  m1 = t1*1e6;  m2 = t2*1e6;
figure('Color','w','Position',[100 100 800 660]);

subplot(3,1,1);
plot(tu, Vc_in, '-', 'Color', col_ctrl, 'LineWidth', 2); hold on; grid on;
plot([m1 m1],[-1 4],'k:'); plot([m2 m2],[-1 4],'k:');
ylabel('V_{ctrl} [V]'); ylim([-0.5 3.5]); xlim([0 max(tu)]);
title('Switch control voltage  (3 V = ON, 0 V = OFF)','Color',col_ctrl);

subplot(3,1,2);
h1 = plot(tu, Vsrc, '-',  'Color', col_VIN, 'LineWidth', 2); hold on; grid on;
h2 = plot(tu, Vc,   '-',  'Color', col_Vc,  'LineWidth', 2);
plot([m1 m1],[-1 7],'k:'); plot([m2 m2],[-1 7],'k:');
plot([0 max(tu)],[2*VIN 2*VIN],'k--');
text(3, 2*VIN+0.4, sprintf('peak = 2*VIN = %g V',2*VIN));
ylabel('voltage [V]'); ylim([-1 7]); xlim([0 max(tu)]);
legend([h1 h2], {'V_{IN} (source)','V_C (capacitor)'}, 'Location','east');
title('Source V_{IN} (blue) overlaid with capacitor voltage V_C (green)');

subplot(3,1,3);
plot(tu, iL*1e3, '-', 'Color', col_iL, 'LineWidth', 2); hold on; grid on;
plot([m1 m1],ylim,'k:'); plot([m2 m2],ylim,'k:'); plot([0 max(tu)],[0 0],'k-');
xlabel('Time  [\mus]'); ylabel('i_L [mA]'); xlim([0 max(tu)]);
title('Loop current  (i_L = 0 at both switch events: zero-current switching)','Color',col_iL);

fprintf('Vc(t2) = %.3f V (theory %g), iL(t2) = %.2e A\n', ...
        interp1(t,Vc,t2), 2*VIN, interp1(t,iL,t2));
